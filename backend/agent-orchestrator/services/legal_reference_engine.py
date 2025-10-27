"""Legal Reference Engine - Provides legal citations to agents"""
import os
import logging
from google.cloud import bigquery
from typing import List, Dict

logger = logging.getLogger(__name__)

class LegalReferenceEngine:
    """Query legal knowledge base for relevant laws and precedents"""
    
    def __init__(self):
        project_id = os.getenv('BIGQUERY_PROJECT_ID') or os.getenv('GCP_PROJECT_ID')
        self.client = bigquery.Client(project=project_id)
        self.dataset = os.getenv('BIGQUERY_DATASET', 'legal_db')
    
    async def get_relevant_laws(self, charges: List[str], jurisdiction: str = 'india') -> List[Dict]:
        """
        Get relevant legal sections based on charges
        
        Requirements: 5.1, 5.2, 5.3, 5.4
        """
        if not charges:
            return []
        
        try:
            if jurisdiction.lower() == 'india':
                return await self._query_ipc(charges)
            else:
                return await self._query_us_code(charges)
        except Exception as e:
            logger.error(f"Error querying legal references: {e}")
            return []
    
    async def _query_ipc(self, charges: List[str]) -> List[Dict]:
        """Query Indian Penal Code sections"""
        # Build search terms
        search_terms = ' OR '.join([f"LOWER(description) LIKE '%{charge.lower()}%'" for charge in charges[:3]])
        
        query = f"""
        SELECT section_number, title, description, penalty
        FROM `{self.dataset}.ipc_sections`
        WHERE is_active = TRUE
        AND ({search_terms})
        LIMIT 5
        """
        
        try:
            query_job = self.client.query(query)
            results = query_job.result()
            
            laws = []
            for row in results:
                laws.append({
                    'jurisdiction': 'india',
                    'section': f"IPC {row.section_number}",
                    'title': row.title,
                    'description': row.description,
                    'penalty': row.penalty
                })
            
            return laws
        except Exception as e:
            logger.error(f"Error querying IPC: {e}")
            return []
    
    async def _query_us_code(self, charges: List[str]) -> List[Dict]:
        """Query US Federal Code sections"""
        search_terms = ' OR '.join([f"LOWER(description) LIKE '%{charge.lower()}%'" for charge in charges[:3]])
        
        query = f"""
        SELECT code_section, title, description, penalty_range
        FROM `{self.dataset}.us_federal_code`
        WHERE is_active = TRUE
        AND ({search_terms})
        LIMIT 5
        """
        
        try:
            query_job = self.client.query(query)
            results = query_job.result()
            
            laws = []
            for row in results:
                laws.append({
                    'jurisdiction': 'us',
                    'section': row.code_section,
                    'title': row.title,
                    'description': row.description,
                    'penalty': row.penalty_range
                })
            
            return laws
        except Exception as e:
            logger.error(f"Error querying US Code: {e}")
            return []
    
    async def get_precedents(self, charges: List[str], jurisdiction: str = 'india') -> List[Dict]:
        """Get relevant case precedents"""
        if not charges:
            return []
        
        search_terms = ' OR '.join([f"'{charge.lower()}'" for charge in charges[:2]])
        
        query = f"""
        SELECT case_name, year, summary, outcome, citation
        FROM `{self.dataset}.precedents`
        WHERE jurisdiction = '{jurisdiction.lower()}'
        AND EXISTS (
            SELECT 1 FROM UNNEST(keywords) AS keyword
            WHERE keyword IN ({search_terms})
        )
        ORDER BY year DESC
        LIMIT 3
        """
        
        try:
            query_job = self.client.query(query)
            results = query_job.result()
            
            precedents = []
            for row in results:
                precedents.append({
                    'case_name': row.case_name,
                    'year': row.year,
                    'summary': row.summary,
                    'outcome': row.outcome,
                    'citation': row.citation
                })
            
            return precedents
        except Exception as e:
            logger.error(f"Error querying precedents: {e}")
            return []
