"""WebSocket Manager"""
import logging
from fastapi import WebSocket
from typing import Dict, List
from google.cloud import firestore

logger = logging.getLogger(__name__)

class WebSocketManager:
    def __init__(self):
        self.connections: Dict[str, List[WebSocket]] = {}
        self.db = firestore.Client()
    
    async def connect(self, session_id: str, websocket: WebSocket):
        await websocket.accept()
        if session_id not in self.connections:
            self.connections[session_id] = []
        self.connections[session_id].append(websocket)
        logger.info(f"WebSocket connected for session {session_id}")
        
        # Send all existing messages for this session
        await self._send_existing_messages(session_id, websocket)
    
    def disconnect(self, session_id: str, websocket: WebSocket):
        if session_id in self.connections:
            self.connections[session_id].remove(websocket)
            logger.info(f"WebSocket disconnected for session {session_id}")
    
    async def broadcast(self, session_id: str, message: dict):
        if session_id in self.connections:
            for ws in self.connections[session_id]:
                try:
                    await ws.send_json(message)
                except Exception as e:
                    logger.error(f"Error broadcasting: {e}")
    
    async def _send_existing_messages(self, session_id: str, websocket: WebSocket):
        """Send all existing messages for a session when WebSocket connects"""
        try:
            messages = self.db.collection('messages').where('sessionId', '==', session_id).order_by('timestamp').stream()
            count = 0
            for msg_doc in messages:
                msg_data = msg_doc.to_dict()
                # Convert Firestore timestamp to ISO string for JSON serialization
                if 'timestamp' in msg_data and msg_data['timestamp']:
                    msg_data['timestamp'] = msg_data['timestamp'].isoformat()
                await websocket.send_json({
                    'type': 'agent_message',
                    'message': msg_data
                })
                count += 1
            logger.info(f"Sent {count} existing messages to WebSocket for session {session_id}")
        except Exception as e:
            logger.error(f"Error sending existing messages: {e}")
