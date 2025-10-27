"""
Storage Client
Handles downloading documents from Google Cloud Storage
"""

import os
import logging
from google.cloud import storage

logger = logging.getLogger(__name__)


class StorageClient:
    """Client for Google Cloud Storage operations"""
    
    def __init__(self):
        self.client = storage.Client()
        self.temp_dir = "/tmp"
    
    async def download_document(self, document_url: str, session_id: str) -> str:
        """
        Download document from Cloud Storage
        
        Args:
            document_url: gs:// URL of the document
            session_id: Session ID for naming the temp file
            
        Returns:
            Path to downloaded file
        """
        try:
            # Parse gs:// URL
            if not document_url.startswith('gs://'):
                raise ValueError(f"Invalid Cloud Storage URL: {document_url}")
            
            # Extract bucket and blob path
            url_parts = document_url[5:].split('/', 1)
            bucket_name = url_parts[0]
            blob_path = url_parts[1] if len(url_parts) > 1 else ''
            
            # Get file extension
            file_extension = os.path.splitext(blob_path)[1]
            
            # Download file
            bucket = self.client.bucket(bucket_name)
            blob = bucket.blob(blob_path)
            
            local_path = os.path.join(self.temp_dir, f"{session_id}{file_extension}")
            blob.download_to_filename(local_path)
            
            logger.info(f"Downloaded document to {local_path}")
            return local_path
            
        except Exception as e:
            logger.error(f"Error downloading document: {str(e)}")
            raise
