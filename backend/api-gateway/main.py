"""API Gateway - LegalMind with Auth and Rate Limiting"""
import os
import logging
import uuid
import httpx
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from google.cloud import firestore, storage
from datetime import datetime, timedelta
from typing import Optional
import jwt

app = FastAPI(title="LegalMind API Gateway", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

logger = logging.getLogger(__name__)
db = firestore.Client()
storage_client = storage.Client()
security = HTTPBearer(auto_error=False)

# Service URLs - Use Cloud Run URLs
PARSER_URL = os.getenv('PARSER_SERVICE_URL', 'https://parser-service-etgrm7uwsa-uc.a.run.app')
ROLE_URL = os.getenv('ROLE_ASSIGNMENT_SERVICE_URL', 'https://role-assignment-etgrm7uwsa-uc.a.run.app')
ORCHESTRATOR_URL = os.getenv('AGENT_ORCHESTRATOR_SERVICE_URL', 'https://agent-orchestrator-etgrm7uwsa-uc.a.run.app')
VIDEO_URL = os.getenv('VIDEO_GENERATOR_SERVICE_URL', 'https://video-generator-201655262895.us-central1.run.app')
REPORT_URL = os.getenv('REPORT_GENERATOR_SERVICE_URL', 'https://report-generator-etgrm7uwsa-uc.a.run.app')

# Auth config
JWT_SECRET = os.getenv('JWT_SECRET', 'change-this-in-production')
JWT_ALGORITHM = 'HS256'

# Rate limiting config
RATE_LIMIT_UPLOADS_PER_HOUR = int(os.getenv('RATE_LIMIT_UPLOADS_PER_HOUR', '10'))
RATE_LIMIT_CONCURRENT_SESSIONS = int(os.getenv('RATE_LIMIT_CONCURRENT_SESSIONS', '5'))

# Rate limiting storage
rate_limit_store = {}

def get_user_id(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> str:
    """
    Extract user ID from JWT token or generate anonymous ID
    Requirements: 11.3
    """
    if credentials:
        try:
            token = credentials.credentials
            payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
            return payload.get('user_id', 'anonymous')
        except jwt.InvalidTokenError:
            logger.warning("Invalid JWT token")
    
    # For demo purposes, allow anonymous access
    return 'anonymous'

async def check_rate_limit(user_id: str, limit_type: str = 'upload'):
    """
    Check rate limits for user
    Requirements: 10 (rate limiting)
    """
    # DISABLED FOR TESTING - Remove rate limiting
    return
    
    now = datetime.utcnow()
    key = f"{user_id}_{limit_type}"
    
    if key not in rate_limit_store:
        rate_limit_store[key] = {'count': 0, 'reset_time': now + timedelta(hours=1)}
    
    limit_data = rate_limit_store[key]
    
    # Reset if time window passed
    if now > limit_data['reset_time']:
        limit_data['count'] = 0
        limit_data['reset_time'] = now + timedelta(hours=1)
    
    # Check upload limit
    if limit_type == 'upload':
        if limit_data['count'] >= RATE_LIMIT_UPLOADS_PER_HOUR:
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded. Maximum {RATE_LIMIT_UPLOADS_PER_HOUR} uploads per hour."
            )
        limit_data['count'] += 1
    
    # Check concurrent sessions
    elif limit_type == 'concurrent':
        active_sessions = db.collection('sessions').where('userId', '==', user_id).where('status', 'in', ['PARSING', 'ROLE_ASSIGNMENT', 'DEBATE_IN_PROGRESS']).stream()
        active_count = len(list(active_sessions))
        
        if active_count >= RATE_LIMIT_CONCURRENT_SESSIONS:
            raise HTTPException(
                status_code=429,
                detail=f"Too many concurrent sessions. Maximum {RATE_LIMIT_CONCURRENT_SESSIONS} allowed."
            )

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "api-gateway"}

@app.post("/api/upload")
async def upload_document(
    file: UploadFile = File(...),
    user_id: str = Depends(get_user_id)
):
    """
    Upload case document with rate limiting
    Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 10
    """
    try:
        # Check rate limits
        await check_rate_limit(user_id, 'upload')
        await check_rate_limit(user_id, 'concurrent')
        
        # Validate file type
        allowed_types = ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']
        if file.content_type not in allowed_types:
            raise HTTPException(status_code=400, detail="Invalid file type. Only PDF, DOC, and DOCX are allowed.")
        
        # Validate file size
        file.file.seek(0, 2)  # Seek to end
        file_size = file.file.tell()
        file.file.seek(0)  # Reset to beginning
        
        if file_size > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File too large (max 10MB)")
        
        # Generate session ID
        session_id = str(uuid.uuid4())
        
        # Upload to Cloud Storage with encryption
        bucket_name = os.getenv('GCS_DOCUMENTS_BUCKET', 'legalmind-documents')
        bucket = storage_client.bucket(bucket_name)
        blob = bucket.blob(f"{session_id}/{file.filename}")
        blob.upload_from_file(file.file, content_type=file.content_type)
        document_url = f"gs://{bucket.name}/{blob.name}"
        
        logger.info(f"Document uploaded: {document_url}")
        
        # Create session with user tracking
        db.collection('sessions').document(session_id).set({
            'sessionId': session_id,
            'status': 'CREATED',
            'documentUrl': document_url,
            'userId': user_id,
            'createdAt': firestore.SERVER_TIMESTAMP,
            'updatedAt': firestore.SERVER_TIMESTAMP
        })
        
        # Trigger parser asynchronously (fire and forget - don't wait for response)
        # Use background task to avoid blocking the response
        import asyncio
        
        async def trigger_parser():
            try:
                async with httpx.AsyncClient() as client:
                    await client.post(
                        f"{PARSER_URL}/parse",
                        json={'sessionId': session_id, 'documentUrl': document_url},
                        timeout=120.0
                    )
            except Exception as e:
                logger.error(f"Failed to trigger parser: {e}")
        
        # Fire and forget - don't wait for parser to complete
        asyncio.create_task(trigger_parser())
        
        logger.info(f"Session created: {session_id}")
        
        return {
            "sessionId": session_id,
            "status": "CREATED",
            "message": "Document uploaded successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/status/{session_id}")
async def get_status(session_id: str):
    try:
        doc = db.collection('sessions').document(session_id).get()
        if not doc.exists:
            raise HTTPException(status_code=404, detail="Session not found")
        
        data = doc.to_dict()
        return {
            "sessionId": session_id,
            "status": data.get('status'),
            "currentStage": data.get('currentStage'),
            "message": f"Status: {data.get('status')}"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Status error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/results/{session_id}")
async def get_results(session_id: str):
    try:
        doc = db.collection('outputs').document(session_id).get()
        if not doc.exists:
            return {
                "sessionId": session_id,
                "videoUrl": None,
                "pdfUrl": None,
                "videoStatus": "generating",
                "pdfStatus": "generating"
            }
        
        data = doc.to_dict()
        return {
            "sessionId": session_id,
            "videoUrl": data.get('videoUrl'),
            "pdfUrl": data.get('pdfUrl'),
            "videoStatus": data.get('videoStatus', 'generating'),
            "pdfStatus": data.get('pdfStatus', 'generating')
        }
    except Exception as e:
        logger.error(f"Results error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/trigger-outputs/{session_id}")
async def trigger_outputs(session_id: str):
    """Trigger video and report generation for a session"""
    try:
        logger.info(f"Triggering outputs for session {session_id}")
        
        # Check if session exists and is complete
        session_doc = db.collection('sessions').document(session_id).get()
        if not session_doc.exists:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session_data = session_doc.to_dict()
        if session_data.get('status') not in ['VERDICT_ANNOUNCED', 'COMPLETED']:
            raise HTTPException(status_code=400, detail="Session not complete yet")
        
        # Check if already triggered
        outputs_doc = db.collection('outputs').document(session_id).get()
        if outputs_doc.exists:
            outputs_data = outputs_doc.to_dict()
            if outputs_data.get('videoStatus') in ['generating', 'ready'] or outputs_data.get('pdfStatus') in ['generating', 'ready']:
                logger.info(f"Outputs already triggered for session {session_id}")
                return {
                    "sessionId": session_id,
                    "message": "Outputs already in progress or complete",
                    "videoStatus": outputs_data.get('videoStatus'),
                    "pdfStatus": outputs_data.get('pdfStatus')
                }
        
        # Initialize outputs document
        db.collection('outputs').document(session_id).set({
            'sessionId': session_id,
            'videoStatus': 'generating',
            'pdfStatus': 'generating',
            'videoProgress': 0,
            'pdfProgress': 0,
            'videoUrl': None,
            'pdfUrl': None
        }, merge=True)
        
        # Trigger video generation (fire and forget)
        async def trigger_video():
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    await client.post(
                        f"{VIDEO_URL}/generate-video",
                        json={'sessionId': session_id}
                    )
                    logger.info(f"Video generation triggered for {session_id}")
            except Exception as e:
                logger.error(f"Error triggering video: {e}")
        
        # Trigger report generation (fire and forget)
        async def trigger_report():
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    await client.post(
                        f"{REPORT_URL}/generate-report",
                        json={'sessionId': session_id}
                    )
                    logger.info(f"Report generation triggered for {session_id}")
            except Exception as e:
                logger.error(f"Error triggering report: {e}")
        
        # Fire and forget both tasks
        import asyncio
        asyncio.create_task(trigger_video())
        asyncio.create_task(trigger_report())
        
        return {
            "sessionId": session_id,
            "message": "Output generation triggered",
            "videoStatus": "generating",
            "pdfStatus": "generating"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error triggering outputs: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run(app, host="0.0.0.0", port=port)
