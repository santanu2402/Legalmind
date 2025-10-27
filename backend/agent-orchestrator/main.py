"""
Agent Orchestrator Service - LegalMind
Coordinates multi-agent courtroom debate
"""

import os
import logging
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.cloud.logging

from services.debate_manager import DebateManager
from services.websocket_manager import WebSocketManager

# Configure logging
if os.getenv('ENABLE_CLOUD_LOGGING', 'false').lower() == 'true':
    client = google.cloud.logging.Client()
    client.setup_logging()
else:
    logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

app = FastAPI(title="LegalMind Agent Orchestrator", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

debate_manager = DebateManager()
ws_manager = WebSocketManager()


class StartDebateRequest(BaseModel):
    sessionId: str


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "agent-orchestrator"}


@app.post("/start-debate")
async def start_debate(request: StartDebateRequest):
    """Start courtroom debate simulation"""
    try:
        logger.info(f"Starting debate for session: {request.sessionId}")
        await debate_manager.start_debate(request.sessionId, ws_manager)
        return {"sessionId": request.sessionId, "status": "debate_started"}
    except Exception as e:
        logger.error(f"Error starting debate: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/courtroom/{session_id}")
async def courtroom_websocket(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time courtroom updates"""
    await ws_manager.connect(session_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(session_id, websocket)


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8003"))
    uvicorn.run(app, host="0.0.0.0", port=port)
