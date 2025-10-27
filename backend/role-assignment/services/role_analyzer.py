"""
Role Analyzer
Analyzes case requirements to determine needed dynamic roles
"""

import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class RoleAnalyzer:
    """
    Analyze case data to determine required dynamic roles
    
    Requirements: 3.1, 3.8, 3.9, 3.10, 3.11
    """
    
    async def analyze_case_requirements(self, parsed_data: Dict) -> List[Dict]:
        """
        Analyze parsed case data and determine required dynamic roles
        
        Returns list of role requirements with context
        """
        requirements = []
        
        entities = parsed_data.get("entities", {})
        charges = parsed_data.get("charges", [])
        evidence = parsed_data.get("evidence", [])
        summary = parsed_data.get("summary", "")
        
        # Check for witnesses with detailed context
        witnesses = entities.get("witnesses", [])
        if witnesses:
            for i, witness in enumerate(witnesses[:2]):  # Limit to 2 witnesses
                # Build detailed witness context
                witness_context = self._build_witness_context(witness, summary, evidence, charges)
                requirements.append({
                    "roleType": "witness",
                    "name": witness,
                    "context": witness_context,
                    "expertise": "eyewitness account",
                    "behavior": {
                        "name": witness,
                        "personality": "observant and detailed" if i == 0 else "nervous but truthful",
                        "credibility": "high"
                    }
                })
                logger.info(f"Added witness requirement: {witness} with detailed context")
        
        # Check for medical expertise need
        medical_keywords = ["injury", "medical", "doctor", "hospital", "forensic", "autopsy", "death", "hurt", "wound"]
        needs_medical = any(
            keyword in " ".join(evidence).lower() or
            keyword in " ".join(charges).lower() or
            keyword in summary.lower()
            for keyword in medical_keywords
        )
        
        if needs_medical:
            medical_context = self._build_medical_context(charges, evidence, summary)
            requirements.append({
                "roleType": "medical_expert",
                "name": "Dr. Sarah Wilson",
                "context": medical_context,
                "expertise": "forensic medicine and pathology",
                "behavior": {
                    "name": "Dr. Sarah Wilson",
                    "personality": "professional and authoritative",
                    "credentials": "Board-certified forensic pathologist with 15 years experience"
                }
            })
            logger.info("Added medical expert requirement with forensic context")
        
        # Check for victim testimony
        victims = entities.get("victims", [])
        if victims:
            victim_name = victims[0]
            victim_context = self._build_victim_context(victim_name, charges, summary)
            requirements.append({
                "roleType": "victim",
                "name": victim_name,
                "context": victim_context,
                "expertise": "personal testimony",
                "behavior": {
                    "name": victim_name,
                    "personality": "traumatized but determined to testify",
                    "emotional_state": "composed but visibly affected"
                }
            })
            logger.info(f"Added victim requirement: {victim_name} with impact context")
        
        # If no dynamic roles needed, add a default eyewitness
        if not requirements:
            default_context = self._build_default_witness_context(charges, summary)
            requirements.append({
                "roleType": "witness",
                "name": "Alex Thompson",
                "context": default_context,
                "expertise": "eyewitness account",
                "behavior": {
                    "name": "Alex Thompson",
                    "personality": "reliable and observant",
                    "credibility": "high"
                }
            })
            logger.info("Added default witness requirement with case context")
        
        logger.info(f"Identified {len(requirements)} dynamic role requirements with detailed contexts")
        return requirements
    
    def _build_witness_context(self, witness_name: str, summary: str, evidence: list, charges: list) -> str:
        """Build detailed context for witness testimony"""
        context = f"You are {witness_name}, an eyewitness who was present at the scene. "
        
        # Extract key details from summary
        if "accident" in summary.lower() or "collision" in summary.lower():
            context += "You witnessed the traffic accident and saw the defendant's vehicle and actions leading up to the collision. "
        elif "assault" in summary.lower() or "attack" in summary.lower():
            context += "You witnessed the assault and can describe the defendant's actions and the victim's condition. "
        else:
            context += "You witnessed the incident and can provide crucial details about what transpired. "
        
        context += f"You observed specific details about the defendant's behavior, the sequence of events, and the aftermath. Your testimony is critical to establishing the facts of the case involving {', '.join(charges[:2])}."
        
        return context
    
    def _build_medical_context(self, charges: list, evidence: list, summary: str) -> str:
        """Build detailed context for medical expert"""
        context = "You are Dr. Sarah Wilson, a board-certified forensic pathologist. "
        
        if "death" in summary.lower() or "negligence" in ' '.join(charges).lower():
            context += "You conducted the autopsy and forensic examination. Your analysis reveals the cause of death, mechanism of injury, and timeline of events. "
        elif "injury" in summary.lower() or "hurt" in ' '.join(charges).lower():
            context += "You examined the victim's injuries and can provide expert medical testimony about the nature, severity, and causation of the injuries. "
        else:
            context += "You analyzed the medical evidence and can provide expert testimony about the physical findings. "
        
        context += "Your testimony will help the jury understand the medical aspects of this case and establish the link between the defendant's actions and the resulting harm."
        
        return context
    
    def _build_victim_context(self, victim_name: str, charges: list, summary: str) -> str:
        """Build detailed context for victim testimony"""
        context = f"You are {victim_name}, the victim in this case. "
        
        if "death" not in summary.lower():  # Victim is alive to testify
            context += "You experienced the incident firsthand and can describe the defendant's actions, your fear and pain during the event, and the lasting impact on your life. "
            context += "Your testimony will provide the jury with a personal account of how this crime has affected you physically, emotionally, and psychologically."
        else:
            context += "You are testifying on behalf of the deceased victim, providing impact testimony about how this loss has affected the family and community."
        
        return context
    
    def _build_default_witness_context(self, charges: list, summary: str) -> str:
        """Build context for default witness when no specific witnesses identified"""
        context = "You are Alex Thompson, a bystander who witnessed the incident. "
        context += f"You can provide testimony about the events related to the charges of {', '.join(charges[:2])}. "
        context += "You observed the defendant's actions and can describe what you saw in detail to help establish the facts of the case."
        
        return context
