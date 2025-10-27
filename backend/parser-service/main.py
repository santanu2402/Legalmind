"""
Parser Service - LegalMind
Extracts structured information from legal case documents
"""

import os
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional
import google.cloud.logging

from services.document_processor import DocumentProcessor
from services.entity_extractor import EntityExtractor
from services.firestore_client import FirestoreClient
from services.pubsub_client import PubSubClient
from services.storage_client import StorageClient
from services.pii_redactor import PIIRedactor

# Configure logging
if os.getenv('ENABLE_CLOUD_LOGGING', 'false').lower() == 'true':
    client = google.cloud.logging.Client()
    client.setup_logging()
else:
    logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="LegalMind Parser Service",
    description="Document parsing and entity extraction service",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
document_processor = DocumentProcessor()
entity_extractor = EntityExtractor()
firestore_client = FirestoreClient()
pubsub_client = PubSubClient()
storage_client = StorageClient()
pii_redactor = PIIRedactor()


# Request/Response Models
class ParseRequest(BaseModel):
    sessionId: str
    documentUrl: str


class Entity(BaseModel):
    accused: List[str] = []
    victims: List[str] = []
    witnesses: List[str] = []
    locations: List[str] = []
    dates: List[str] = []


class TimelineEvent(BaseModel):
    date: str
    event: str


class ParseResponse(BaseModel):
    sessionId: str
    entities: dict
    charges: List[str]
    evidence: List[str]
    timeline: List[dict]
    caseType: str


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "parser-service",
        "version": "1.0.0"
    }


@app.post("/parse", response_model=ParseResponse)
async def parse_document(request: ParseRequest):
    """
    Parse a legal case document and extract structured information
    
    Requirements: 2.1, 2.2, 2.3, 2.4
    """
    try:
        logger.info(f"Starting document parsing for session: {request.sessionId}")
        
        # Update session status to PARSING
        await firestore_client.update_session_status(request.sessionId, "PARSING")
        
        # Download document from Cloud Storage
        logger.info(f"Downloading document from: {request.documentUrl}")
        document_path = await storage_client.download_document(
            request.documentUrl,
            request.sessionId
        )
        
        # Extract text from document
        logger.info("Extracting text from document")
        text_content = await document_processor.extract_text(document_path)
        
        if not text_content or len(text_content.strip()) < 100:
            logger.error("Insufficient text extracted from document")
            await firestore_client.update_session_status(request.sessionId, "ERROR")
            raise HTTPException(
                status_code=400,
                detail="Insufficient information extracted from document. Please provide a more detailed case file."
            )
        
        # Redact PII before processing
        logger.info("Redacting PII from document")
        redacted_text = pii_redactor.redact_text(text_content)
        redaction_map = pii_redactor.get_redaction_map()
        logger.info(f"Redacted {len(redaction_map)} PII items")
        
        # Extract entities using Gemini (on redacted text)
        logger.info("Extracting entities with Gemini")
        entities = await entity_extractor.extract_entities(redacted_text)
        
        # Extract charges
        logger.info("Extracting charges")
        charges = await entity_extractor.extract_charges(redacted_text)
        
        # Extract evidence
        logger.info("Extracting evidence")
        evidence = await entity_extractor.extract_evidence(redacted_text)
        
        # Build timeline
        logger.info("Building timeline")
        timeline = await entity_extractor.build_timeline(redacted_text, entities.dates)
        
        # Determine case type
        case_type = "criminal" if any(
            keyword in text_content.lower() 
            for keyword in ["murder", "assault", "theft", "robbery", "criminal"]
        ) else "civil"
        
        # Prepare response - convert Pydantic models to dicts
        response = ParseResponse(
            sessionId=request.sessionId,
            entities={
                "accused": entities.accused,
                "victims": entities.victims,
                "witnesses": entities.witnesses,
                "locations": entities.locations,
                "dates": entities.dates
            },
            charges=charges,
            evidence=evidence,
            timeline=[{"date": t.date, "event": t.event} for t in timeline],
            caseType=case_type
        )
        
        # Store parsed data in Firestore
        logger.info("Storing parsed data in Firestore")
        # response.entities and response.timeline are already dicts/lists
        parsed_data = {
            "sessionId": response.sessionId,
            "entities": response.entities,  # Already a dict
            "charges": response.charges,
            "evidence": response.evidence,
            "timeline": response.timeline,  # Already a list of dicts
            "caseType": response.caseType
        }
        await firestore_client.store_parsed_case(request.sessionId, parsed_data)
        
        # Update session status to ROLE_ASSIGNMENT
        await firestore_client.update_session_status(request.sessionId, "ROLE_ASSIGNMENT")
        
        # Trigger role assignment service directly via HTTP
        logger.info("Triggering role assignment service")
        try:
            import httpx
            role_assignment_url = os.getenv('ROLE_ASSIGNMENT_SERVICE_URL', 'https://role-assignment-etgrm7uwsa-uc.a.run.app')
            async with httpx.AsyncClient() as client:
                await client.post(
                    f"{role_assignment_url}/assign-roles",
                    json={'sessionId': request.sessionId},
                    timeout=60.0
                )
            logger.info(f"Role assignment triggered for session: {request.sessionId}")
        except Exception as e:
            logger.error(f"Failed to trigger role assignment: {str(e)}")
            # Don't fail the whole request if role assignment trigger fails
        
        logger.info(f"Document parsing completed for session: {request.sessionId}")
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error parsing document: {str(e)}", exc_info=True)
        await firestore_client.update_session_status(request.sessionId, "ERROR")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to parse document: {str(e)}"
        )


@app.get("/status/{session_id}")
async def get_parsing_status(session_id: str):
    """Get parsing status for a session"""
    try:
        session = await firestore_client.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return {
            "sessionId": session_id,
            "status": session.get("status"),
            "message": "Parsing in progress" if session.get("status") == "PARSING" else "Parsing complete"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8001"))
    uvicorn.run(app, host="0.0.0.0", port=port)
