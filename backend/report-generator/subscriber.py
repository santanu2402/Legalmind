"""
Pub/Sub Subscriber for Report Generator
Listens for verdict-announced events
"""
import os
import logging
from google.cloud import pubsub_v1
import httpx
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

project_id = os.getenv('GCP_PROJECT_ID')
subscription_id = 'verdict-announced-sub-report'
report_service_url = os.getenv('REPORT_GENERATOR_SERVICE_URL', 'http://localhost:8005')

def callback(message):
    """Process verdict-announced message"""
    try:
        data = json.loads(message.data.decode('utf-8'))
        session_id = data.get('sessionId')
        
        logger.info(f"Received verdict-announced for session {session_id}")
        
        # Trigger report generation
        response = httpx.post(
            f"{report_service_url}/generate-report",
            json={'sessionId': session_id},
            timeout=120.0
        )
        
        if response.status_code == 200:
            logger.info(f"Report generation completed for session {session_id}")
            message.ack()
        else:
            logger.error(f"Report generation failed: {response.text}")
            message.nack()
            
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        message.nack()

def main():
    """Start subscriber"""
    subscriber = pubsub_v1.SubscriberClient()
    subscription_path = subscriber.subscription_path(project_id, subscription_id)
    
    logger.info(f"Listening for messages on {subscription_path}")
    
    streaming_pull_future = subscriber.subscribe(subscription_path, callback=callback)
    
    try:
        streaming_pull_future.result()
    except KeyboardInterrupt:
        streaming_pull_future.cancel()

if __name__ == '__main__':
    main()
