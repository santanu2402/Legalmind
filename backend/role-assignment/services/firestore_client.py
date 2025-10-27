"""
Firestore Client for Role Assignment Service
"""

import os
import logging
from typing import Dict, List, Optional
from google.cloud import firestore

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
        self.roles_collection = self.db.collection('roles')
        self.dynamic_allocations_collection = self.db.collection('dynamic_agent_allocations')
    
    async def get_parsed_case(self, session_id: str) -> Optional[Dict]:
        """Get parsed case data"""
        try:
            doc = self.parsed_cases_collection.document(session_id).get()
            if doc.exists:
                return doc.to_dict()
            return None
        except Exception as e:
            logger.error(f"Error getting parsed case: {str(e)}")
            raise
    
    async def update_session_status(self, session_id: str, status: str):
        """Update session status"""
        try:
            self.sessions_collection.document(session_id).update({
                'status': status,
                'updatedAt': firestore.SERVER_TIMESTAMP
            })
            logger.info(f"Updated session {session_id} status to {status}")
        except Exception as e:
            logger.error(f"Error updating session status: {str(e)}")
            raise
    
    async def store_fixed_roles(self, session_id: str, fixed_agents: List[Dict]):
        """
        Store fixed agent role assignments
        
        Requirements: 3.13
        """
        try:
            batch = self.db.batch()
            
            for agent in fixed_agents:
                doc_id = f"{session_id}_{agent['agentId']}"
                doc_ref = self.roles_collection.document(doc_id)
                
                batch.set(doc_ref, {
                    'sessionId': session_id,
                    'agentId': agent['agentId'],
                    'agentType': agent['agentType'],
                    'roleType': agent['roleType'],
                    'name': agent['name'],
                    'context': agent['context'],
                    'personality': agent.get('personality', {}),
                    'assignedAt': firestore.SERVER_TIMESTAMP
                })
            
            batch.commit()
            logger.info(f"Stored {len(fixed_agents)} fixed role assignments for session {session_id}")
            
        except Exception as e:
            logger.error(f"Error storing fixed roles: {str(e)}")
            raise
    
    async def store_dynamic_allocations(self, session_id: str, dynamic_agents: List[Dict]):
        """
        Store dynamic agent allocations
        
        Requirements: 3.13
        """
        try:
            batch = self.db.batch()
            
            for agent in dynamic_agents:
                doc_id = f"{session_id}_{agent['agentId']}"
                doc_ref = self.dynamic_allocations_collection.document(doc_id)
                
                batch.set(doc_ref, {
                    'sessionId': session_id,
                    'agentId': agent['agentId'],
                    'agentType': agent['agentType'],
                    'roleType': agent['roleType'],
                    'name': agent['name'],
                    'context': agent['context'],
                    'expertise': agent.get('expertise', ''),
                    'behavior': agent.get('behavior', {}),
                    'memory': [],
                    'assignedAt': firestore.SERVER_TIMESTAMP
                })
            
            batch.commit()
            logger.info(f"Stored {len(dynamic_agents)} dynamic allocations for session {session_id}")
            
        except Exception as e:
            logger.error(f"Error storing dynamic allocations: {str(e)}")
            raise
