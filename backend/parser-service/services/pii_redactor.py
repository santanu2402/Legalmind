"""
PII Redaction Service
Redacts personally identifiable information from case documents
"""

import re
import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


class PIIRedactor:
    """
    Redact PII from text before processing
    Requirements: 11.2
    """
    
    def __init__(self):
        # Patterns for PII detection
        self.patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'\b(?:\+?1[-.]?)?\(?([0-9]{3})\)?[-.]?([0-9]{3})[-.]?([0-9]{4})\b',
            'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
            'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'address': r'\b\d+\s+[\w\s]+(?:street|st|avenue|ave|road|rd|highway|hwy|square|sq|trail|trl|drive|dr|court|ct|parkway|pkwy|circle|cir|boulevard|blvd)\b',
        }
        
        self.redaction_map = {}
    
    def redact_text(self, text: str) -> str:
        """
        Redact PII from text while maintaining structure
        """
        redacted_text = text
        
        try:
            # Redact emails
            emails = re.findall(self.patterns['email'], text, re.IGNORECASE)
            for email in emails:
                redacted = f"[EMAIL_{len(self.redaction_map)}]"
                self.redaction_map[redacted] = email
                redacted_text = redacted_text.replace(email, redacted)
            
            # Redact phone numbers
            phones = re.findall(self.patterns['phone'], text)
            for phone in phones:
                phone_str = ''.join(phone)
                redacted = f"[PHONE_{len(self.redaction_map)}]"
                self.redaction_map[redacted] = phone_str
                redacted_text = re.sub(self.patterns['phone'], redacted, redacted_text, count=1)
            
            # Redact SSN
            ssns = re.findall(self.patterns['ssn'], text)
            for ssn in ssns:
                redacted = f"[SSN_{len(self.redaction_map)}]"
                self.redaction_map[redacted] = ssn
                redacted_text = redacted_text.replace(ssn, redacted)
            
            # Redact credit cards
            cards = re.findall(self.patterns['credit_card'], text)
            for card in cards:
                redacted = f"[CARD_{len(self.redaction_map)}]"
                self.redaction_map[redacted] = card
                redacted_text = redacted_text.replace(card, redacted)
            
            # Redact addresses (basic pattern)
            addresses = re.findall(self.patterns['address'], text, re.IGNORECASE)
            for address in addresses:
                redacted = f"[ADDRESS_{len(self.redaction_map)}]"
                self.redaction_map[redacted] = address
                redacted_text = redacted_text.replace(address, redacted)
            
            logger.info(f"Redacted {len(self.redaction_map)} PII items")
            return redacted_text
            
        except Exception as e:
            logger.error(f"Error redacting PII: {e}")
            return text  # Return original if redaction fails
    
    def get_redaction_map(self) -> Dict[str, str]:
        """Get mapping of redacted placeholders to original values"""
        return self.redaction_map.copy()
    
    def restore_text(self, text: str) -> str:
        """Restore original PII (for authorized use only)"""
        restored_text = text
        for placeholder, original in self.redaction_map.items():
            restored_text = restored_text.replace(placeholder, original)
        return restored_text
