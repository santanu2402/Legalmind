"""
Pub/Sub Client for Role Assignment Service
"""

import os
import logging
import json
from google.cloud import pubsub_v1

logger = logging.getLogger(__name__)


class PubSubClient:
    """Client for Google Cloud Pub/Sub operations"""
    
    def __init__(self):
        project_id = os.getenv('GCP_PROJECT_ID')
        if not project_id:
            raise ValueError("GCP_PROJECT_ID environment variable not set")
        
        self.project_id = project_id
        self.publisher = pubsub_v1.PublisherClient()
        self.roles_assigned_topic = os.getenv('PUBSUB_ROLE_ASSIGNMENT_TOPIC', 'roles-assigned')
    
    async def publish_roles_assigned(self, session_id: str):
        """
        Publish message to trigger agent orchestrator service
        
        Requirements: 3.13
        """
        try:
            topic_path = self.publisher.topic_path(self.project_id, self.roles_assigned_topic)
            
            message_data = json.dumps({
                'sessionId': session_id,
                'event': 'roles_assigned'
            }).encode('utf-8')
            
            future = self.publisher.publish(topic_path, message_data)
            message_id = future.result()
            
            logger.info(f"Published roles assigned message for session {session_id}, message ID: {message_id}")
            
        except Exception as e:
            logger.error(f"Error publishing to Pub/Sub: {str(e)}")
            # Don't raise - this is not critical
