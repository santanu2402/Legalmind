"""
Firestore Client
Handles all Firestore database operations
"""

import os
import logging
from typing import Dict, Optional
from google.cloud import firestore
from datetime import datetime

logger = logging.getLogger(__name__)


class FirestoreClient:
    """Client for Firestore database operations"""
    
    def __init__(self):
        project_id = os.getenv('FIRESTORE_PROJECT_ID')
        if not project_id:
            raise ValueError("FIRESTORE_PROJECT_ID environment variable not set")
        
        self.db = firestore.Client(project=project_id)
        self.sessions_collection = self.db.collection('sessions')
        self.parsed_cases_collection = self.db.collection('parsed_cases')
    
    async def get_session(self, session_id: str) -> Optional[Dict]:
        """Get session document"""
        try:
            doc = self.sessions_collection.document(session_id).get()
            if doc.exists:
                return doc.to_dict()
            return None
        except Exception as e:
            logger.error(f"Error getting session: {str(e)}")
            raise
    
    async def update_session_status(self, session_id: str, status: str):
        """
        Update session status
        
        Requirements: 10.4
        """
        try:
            self.sessions_collection.document(session_id).update({
                'status': status,
                'updatedAt': firestore.SERVER_TIMESTAMP
            })
            logger.info(f"Updated session {session_id} status to {status}")
        except Exception as e:
            logger.error(f"Error updating session status: {str(e)}")
            raise
    
    async def store_parsed_case(self, session_id: str, parsed_data: Dict):
        """
        Store parsed case data in Firestore
        
        Requirements: 2.4
        """
        try:
            self.parsed_cases_collection.document(session_id).set({
                'sessionId': session_id,
                'entities': parsed_data.get('entities', {}),
                'charges': parsed_data.get('charges', []),
                'evidence': parsed_data.get('evidence', []),
                'timeline': parsed_data.get('timeline', []),
                'caseType': parsed_data.get('caseType', 'unknown'),
                'parsedAt': firestore.SERVER_TIMESTAMP
            })
            logger.info(f"Stored parsed case data for session {session_id}")
        except Exception as e:
            logger.error(f"Error storing parsed case: {str(e)}")
            raise
