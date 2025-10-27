"""
Entity Extractor
Uses Gemini 2.5 Flash to extract entities, charges, and evidence from legal documents
Fast and efficient for entity extraction tasks
"""

import os
import logging
import json
import re
from typing import List, Dict
from google import genai
from google.genai import types
from pydantic import BaseModel

logger = logging.getLogger(__name__)


class Entity(BaseModel):
    accused: List[str] = []
    victims: List[str] = []
    witnesses: List[str] = []
    locations: List[str] = []
    dates: List[str] = []


class TimelineEvent(BaseModel):
    date: str
    event: str


class EntityExtractor:
    """Extract structured entities from legal case text using Gemini 2.5 Flash"""
    
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable not set")
        
        # Initialize Gemini API client (NOT Vertex AI)
        self.client = genai.Client(api_key=api_key)
        # Use Gemini 2.5 Flash for fast entity extraction
        self.model_name = "gemini-2.5-flash"
        logger.info(f"EntityExtractor initialized with {self.model_name}")
    
    async def extract_entities(self, text: str) -> Entity:
        """
        Extract named entities from case text using Gemini 2.5 Flash
        
        Requirements: 2.1
        """
        prompt_text = f"""
        Analyze the following legal case document and extract the following entities.
        Return ONLY a valid JSON object with these exact keys, no additional text:
        
        {{
            "accused": ["list of accused persons"],
            "victims": ["list of victims"],
            "witnesses": ["list of witnesses"],
            "locations": ["list of locations mentioned"],
            "dates": ["list of dates in YYYY-MM-DD format"]
        }}
        
        Case Document:
        {text[:8000]}
        
        JSON Response:
        """
        
        try:
            contents = [
                types.Content(
                    role="user",
                    parts=[types.Part(text=prompt_text)]
                )
            ]
            
            config = types.GenerateContentConfig(
                temperature=0.3,  # Lower temperature for consistent extraction
                top_p=1,
                max_output_tokens=2048
            )
            
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=config
            )
            
            result_text = response.text.strip()
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                result_text = json_match.group(0)
            
            entities_dict = json.loads(result_text)
            return Entity(**entities_dict)
            
        except Exception as e:
            logger.error(f"Error extracting entities: {str(e)}")
            # Return empty entities on error
            return Entity()
    
    async def extract_charges(self, text: str) -> List[str]:
        """
        Extract criminal/civil charges from case text using Gemini 2.5 Flash
        
        Requirements: 2.1
        """
        prompt_text = f"""
        Analyze the following legal case document and extract all criminal or civil charges mentioned.
        Return ONLY a JSON array of charge strings, no additional text.
        
        Example: ["murder", "assault", "theft"]
        
        Case Document:
        {text[:8000]}
        
        JSON Array:
        """
        
        try:
            contents = [
                types.Content(
                    role="user",
                    parts=[types.Part(text=prompt_text)]
                )
            ]
            
            config = types.GenerateContentConfig(
                temperature=0.3,
                top_p=1,
                max_output_tokens=1024
            )
            
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=config
            )
            
            result_text = response.text.strip()
            
            # Extract JSON array from response
            json_match = re.search(r'\[.*\]', result_text, re.DOTALL)
            if json_match:
                result_text = json_match.group(0)
            
            charges = json.loads(result_text)
            return charges if isinstance(charges, list) else []
            
        except Exception as e:
            logger.error(f"Error extracting charges: {str(e)}")
            return []
    
    async def extract_evidence(self, text: str) -> List[str]:
        """
        Extract evidence references from case text using Gemini 2.5 Flash
        
        Requirements: 2.2
        """
        prompt_text = f"""
        Analyze the following legal case document and extract all evidence items mentioned.
        Include physical evidence, documents, testimonies, forensic reports, etc.
        Return ONLY a JSON array of evidence strings, no additional text.
        
        Example: ["medical report", "witness statement", "fingerprint analysis", "CCTV footage"]
        
        Case Document:
        {text[:8000]}
        
        JSON Array:
        """
        
        try:
            contents = [
                types.Content(
                    role="user",
                    parts=[types.Part(text=prompt_text)]
                )
            ]
            
            config = types.GenerateContentConfig(
                temperature=0.3,
                top_p=1,
                max_output_tokens=1024
            )
            
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=config
            )
            
            result_text = response.text.strip()
            
            # Extract JSON array from response
            json_match = re.search(r'\[.*\]', result_text, re.DOTALL)
            if json_match:
                result_text = json_match.group(0)
            
            evidence = json.loads(result_text)
            return evidence if isinstance(evidence, list) else []
            
        except Exception as e:
            logger.error(f"Error extracting evidence: {str(e)}")
            return []
    
    async def build_timeline(self, text: str, dates: List[str]) -> List[TimelineEvent]:
        """
        Build a timeline of events from case text using Gemini 2.5 Flash
        
        Requirements: 2.3
        """
        prompt_text = f"""
        Analyze the following legal case document and create a chronological timeline of key events.
        Use the dates provided and match them with events described in the document.
        Return ONLY a JSON array of timeline events, no additional text.
        
        Format:
        [
            {{"date": "YYYY-MM-DD", "event": "Description of what happened"}},
            {{"date": "YYYY-MM-DD", "event": "Description of what happened"}}
        ]
        
        Dates found: {', '.join(dates[:10])}
        
        Case Document:
        {text[:8000]}
        
        JSON Array:
        """
        
        try:
            contents = [
                types.Content(
                    role="user",
                    parts=[types.Part(text=prompt_text)]
                )
            ]
            
            config = types.GenerateContentConfig(
                temperature=0.3,
                top_p=1,
                max_output_tokens=2048
            )
            
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=config
            )
            
            result_text = response.text.strip()
            
            # Extract JSON array from response
            json_match = re.search(r'\[.*\]', result_text, re.DOTALL)
            if json_match:
                result_text = json_match.group(0)
            
            timeline_data = json.loads(result_text)
            
            if isinstance(timeline_data, list):
                return [TimelineEvent(**event) for event in timeline_data]
            return []
            
        except Exception as e:
            logger.error(f"Error building timeline: {str(e)}")
            return []
