"""
Role Assignment Service - LegalMind
Dynamically assigns courtroom roles based on case analysis
"""

import os
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import google.cloud.logging

from services.agent_pool_manager import AgentPoolManager
from services.role_analyzer import RoleAnalyzer
from services.firestore_client import FirestoreClient
from services.pubsub_client import PubSubClient

# Configure logging
if os.getenv('ENABLE_CLOUD_LOGGING', 'false').lower() == 'true':
    client = google.cloud.logging.Client()
    client.setup_logging()
else:
    logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="LegalMind Role Assignment Service",
    description="Dynamic courtroom role assignment service",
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
agent_pool_manager = AgentPoolManager()
role_analyzer = RoleAnalyzer()
firestore_client = FirestoreClient()
pubsub_client = PubSubClient()


# Request/Response Models
class AssignRolesRequest(BaseModel):
    sessionId: str
    parsedData: Optional[Dict] = None


class RoleAssignment(BaseModel):
    roleType: str
    agentId: str
    agentType: str
    name: str
    context: str
    personality: Optional[Dict] = None
    expertise: Optional[str] = None
    behavior: Optional[Dict] = None


class AssignRolesResponse(BaseModel):
    sessionId: str
    fixedAgents: List[RoleAssignment]
    dynamicAgents: List[RoleAssignment]


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "role-assignment-service",
        "version": "1.0.0"
    }


@app.post("/assign-roles", response_model=AssignRolesResponse)
async def assign_roles(request: AssignRolesRequest):
    """
    Assign fixed and dynamic agents to courtroom roles
    
    Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8, 3.9, 3.10, 3.11, 3.12, 3.13
    """
    try:
        logger.info(f"Starting role assignment for session: {request.sessionId}")
        
        # Get parsed case data if not provided
        if not request.parsedData:
            parsed_case = await firestore_client.get_parsed_case(request.sessionId)
            if not parsed_case:
                raise HTTPException(
                    status_code=404,
                    detail="Parsed case data not found"
                )
            request.parsedData = parsed_case
        
        # Analyze case requirements for dynamic roles
        logger.info("Analyzing case requirements")
        case_requirements = await role_analyzer.analyze_case_requirements(
            request.parsedData
        )
        
        # Assign fixed agents (always present)
        logger.info("Assigning fixed core agents")
        fixed_agents = agent_pool_manager.assign_fixed_agents(
            request.sessionId,
            request.parsedData
        )
        
        # Allocate dynamic agents based on case needs
        logger.info("Allocating dynamic agents")
        dynamic_agents = agent_pool_manager.allocate_dynamic_agents(
            request.sessionId,
            case_requirements
        )
        
        # Store role assignments in Firestore
        logger.info("Storing role assignments in Firestore")
        await firestore_client.store_fixed_roles(request.sessionId, fixed_agents)
        await firestore_client.store_dynamic_allocations(request.sessionId, dynamic_agents)
        
        # Update session status
        await firestore_client.update_session_status(
            request.sessionId,
            "DEBATE_IN_PROGRESS"
        )
        
        # Trigger agent orchestrator directly via HTTP
        logger.info("Triggering agent orchestrator service")
        try:
            import httpx
            orchestrator_url = os.getenv('AGENT_ORCHESTRATOR_URL', 'https://agent-orchestrator-etgrm7uwsa-uc.a.run.app')
            async with httpx.AsyncClient() as client:
                await client.post(
                    f"{orchestrator_url}/start-debate",
                    json={'sessionId': request.sessionId},
                    timeout=60.0
                )
            logger.info(f"Debate started for session: {request.sessionId}")
        except Exception as e:
            logger.error(f"Failed to start debate: {str(e)}")
            # Don't fail the whole request if debate trigger fails
        
        logger.info(f"Role assignment completed for session: {request.sessionId}")
        
        return AssignRolesResponse(
            sessionId=request.sessionId,
            fixedAgents=[RoleAssignment(**agent) for agent in fixed_agents],
            dynamicAgents=[RoleAssignment(**agent) for agent in dynamic_agents]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error assigning roles: {str(e)}", exc_info=True)
        await firestore_client.update_session_status(request.sessionId, "ERROR")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to assign roles: {str(e)}"
        )


@app.post("/release-agents/{session_id}")
async def release_agents(session_id: str):
    """
    Release dynamic agents back to pool after case completion
    
    Requirements: 3.14
    """
    try:
        logger.info(f"Releasing agents for session: {session_id}")
        agent_pool_manager.release_agents(session_id)
        
        return {
            "sessionId": session_id,
            "message": "Dynamic agents released back to pool"
        }
    except Exception as e:
        logger.error(f"Error releasing agents: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/pool-status")
async def get_pool_status():
    """Get current agent pool status"""
    try:
        status = agent_pool_manager.get_pool_status()
        return status
    except Exception as e:
        logger.error(f"Error getting pool status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8002"))
    uvicorn.run(app, host="0.0.0.0", port=port)
