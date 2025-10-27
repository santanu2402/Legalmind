"""
Pub/Sub Client
Handles publishing messages to Pub/Sub topics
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
        self.parser_complete_topic = os.getenv('PUBSUB_PARSER_TOPIC', 'parser-complete')
    
    async def publish_parser_complete(self, session_id: str):
        """
        Publish message to trigger role assignment service
        
        Requirements: 2.4
        """
        try:
            topic_path = self.publisher.topic_path(self.project_id, self.parser_complete_topic)
            
            message_data = json.dumps({
                'sessionId': session_id,
                'event': 'parser_complete'
            }).encode('utf-8')
            
            future = self.publisher.publish(topic_path, message_data)
            message_id = future.result()
            
            logger.info(f"Published parser complete message for session {session_id}, message ID: {message_id}")
            
        except Exception as e:
            logger.error(f"Error publishing to Pub/Sub: {str(e)}")
            # Don't raise - this is not critical for the parsing flow
