"""
Document Processor
Handles text extraction from PDF, DOC, and DOCX files
"""

import os
import logging
from typing import Optional
import PyPDF2
import docx
from pdf2image import convert_from_path
import pytesseract

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Process legal documents and extract text content"""
    
    def __init__(self):
        self.temp_dir = "/tmp"
    
    async def extract_text(self, document_path: str) -> str:
        """
        Extract text from document based on file type
        
        Args:
            document_path: Path to the document file
            
        Returns:
            Extracted text content
        """
        file_extension = os.path.splitext(document_path)[1].lower()
        
        try:
            if file_extension == '.pdf':
                return await self._extract_from_pdf(document_path)
            elif file_extension in ['.doc', '.docx']:
                return await self._extract_from_docx(document_path)
            else:
                raise ValueError(f"Unsupported file type: {file_extension}")
        except Exception as e:
            logger.error(f"Error extracting text: {str(e)}")
            raise
    
    async def _extract_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        
        try:
            # Try PyPDF2 first (for text-based PDFs)
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            # If no text extracted, try OCR
            if len(text.strip()) < 100:
                logger.info("Insufficient text from PyPDF2, attempting OCR")
                text = await self._extract_with_ocr(pdf_path)
            
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error extracting from PDF: {str(e)}")
            # Fallback to OCR
            return await self._extract_with_ocr(pdf_path)
    
    async def _extract_from_docx(self, docx_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = docx.Document(docx_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting from DOCX: {str(e)}")
            raise
    
    async def _extract_with_ocr(self, pdf_path: str) -> str:
        """Extract text using OCR (for scanned PDFs)"""
        try:
            logger.info("Converting PDF to images for OCR")
            images = convert_from_path(pdf_path)
            
            text = ""
            for i, image in enumerate(images):
                logger.info(f"Processing page {i+1} with OCR")
                page_text = pytesseract.image_to_string(image)
                text += page_text + "\n"
            
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error with OCR: {str(e)}")
            raise
    
    def cleanup(self, file_path: str):
        """Remove temporary file"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Cleaned up temporary file: {file_path}")
        except Exception as e:
            logger.warning(f"Failed to cleanup file {file_path}: {str(e)}")
