"""
Agent Pool Manager
Manages fixed core agents and dynamic agent pool allocation
"""

import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class AgentPoolManager:
    """
    Manages agent pool with fixed core agents and dynamic agents
    
    Requirements: 3.2, 3.3, 3.14
    """
    
    def __init__(self):
        # Fixed core agents - always available
        self.fixed_agents = {
            "judge": {
                "agentId": "fixed-judge-001",
                "name": "Judge Anderson",
                "personality": {
                    "traits": ["impartial", "authoritative", "analytical"],
                    "speaking_style": "formal and measured",
                    "decision_making": "evidence-based and precedent-aware"
                }
            },
            "prosecutor": {
                "agentId": "fixed-prosecutor-001",
                "name": "District Attorney Martinez",
                "personality": {
                    "traits": ["assertive", "detail-oriented", "persuasive"],
                    "speaking_style": "confident and direct",
                    "approach": "build strong case through evidence"
                }
            },
            "defense": {
                "agentId": "fixed-defense-001",
                "name": "Defense Attorney Johnson",
                "personality": {
                    "traits": ["protective", "skeptical", "strategic"],
                    "speaking_style": "questioning and defensive",
                    "approach": "establish reasonable doubt"
                }
            },
            "accused": {
                "agentId": "fixed-accused-001",
                "name": "Defendant",
                "personality": {
                    "traits": ["defensive", "emotional", "variable"],
                    "speaking_style": "varies by case context",
                    "approach": "maintain innocence or explain actions"
                }
            },
            "investigator": {
                "agentId": "fixed-investigator-001",
                "name": "Detective Smith",
                "personality": {
                    "traits": ["methodical", "factual", "observant"],
                    "speaking_style": "precise and technical",
                    "approach": "present timeline and evidence chain"
                }
            }
        }
        
        # Dynamic agent pool - can assume any role (increased to 7 for flexibility)
        self.dynamic_pool = [
            {"agentId": "dynamic-001", "available": True},
            {"agentId": "dynamic-002", "available": True},
            {"agentId": "dynamic-003", "available": True},
            {"agentId": "dynamic-004", "available": True},
            {"agentId": "dynamic-005", "available": True},
            {"agentId": "dynamic-006", "available": True},
            {"agentId": "dynamic-007", "available": True}
        ]
        
        # Track allocations: sessionId -> [agent_ids]
        # Using stateless approach - agents are created per session and don't need pool tracking
        self.allocated_agents: Dict[str, List[str]] = {}
    
    def assign_fixed_agents(self, session_id: str, parsed_data: Dict) -> List[Dict]:
        """
        Assign all fixed core agents to the case
        
        Requirements: 3.3, 3.4, 3.5, 3.6, 3.7
        """
        fixed_assignments = []
        
        # Get accused name from parsed data
        accused_name = "Defendant"
        if parsed_data.get("entities", {}).get("accused"):
            accused_name = parsed_data["entities"]["accused"][0]
        
        # Build case context
        charges = ", ".join(parsed_data.get("charges", []))
        case_type = parsed_data.get("caseType", "criminal")
        
        # Assign Judge
        fixed_assignments.append({
            "roleType": "judge",
            "agentId": self.fixed_agents["judge"]["agentId"],
            "agentType": "fixed",
            "name": self.fixed_agents["judge"]["name"],
            "context": f"Presiding over {case_type} case involving {charges}",
            "personality": self.fixed_agents["judge"]["personality"]
        })
        
        # Assign Prosecutor
        fixed_assignments.append({
            "roleType": "prosecutor",
            "agentId": self.fixed_agents["prosecutor"]["agentId"],
            "agentType": "fixed",
            "name": self.fixed_agents["prosecutor"]["name"],
            "context": f"Prosecuting {accused_name} for {charges}",
            "personality": self.fixed_agents["prosecutor"]["personality"]
        })
        
        # Assign Defense
        fixed_assignments.append({
            "roleType": "defense",
            "agentId": self.fixed_agents["defense"]["agentId"],
            "agentType": "fixed",
            "name": self.fixed_agents["defense"]["name"],
            "context": f"Defending {accused_name} against charges of {charges}",
            "personality": self.fixed_agents["defense"]["personality"]
        })
        
        # Assign Accused
        fixed_assignments.append({
            "roleType": "accused",
            "agentId": self.fixed_agents["accused"]["agentId"],
            "agentType": "fixed",
            "name": accused_name,
            "context": f"Defendant charged with {charges}",
            "personality": self.fixed_agents["accused"]["personality"]
        })
        
        # Assign Primary Investigator
        fixed_assignments.append({
            "roleType": "investigator",
            "agentId": self.fixed_agents["investigator"]["agentId"],
            "agentType": "fixed",
            "name": self.fixed_agents["investigator"]["name"],
            "context": f"Lead investigator presenting findings on {charges}",
            "personality": self.fixed_agents["investigator"]["personality"]
        })
        
        logger.info(f"Assigned {len(fixed_assignments)} fixed agents for session {session_id}")
        return fixed_assignments
    
    def allocate_dynamic_agents(
        self,
        session_id: str,
        case_requirements: List[Dict]
    ) -> List[Dict]:
        """
        Allocate dynamic agents from pool based on case needs - STATELESS VERSION
        Each session gets fresh dynamic agents with unique IDs
        No limit on number of agents - allocate as many as needed
        
        Requirements: 3.8, 3.9, 3.10, 3.11, 3.12
        """
        dynamic_assignments = []
        
        # Generate unique agent IDs for this session (stateless approach)
        # This ensures each session gets its own agents without pool exhaustion
        agent_counter = 1
        
        logger.info(f"Allocating {len(case_requirements)} dynamic agents for session {session_id}")
        
        # Allocate agents to required roles - NO LIMIT
        for requirement in case_requirements:
            # Create a unique agent ID for this session
            agent_id = f"dynamic-{session_id[:8]}-{agent_counter:03d}"
            agent_counter += 1
            
            # Get role-specific behavior from requirement or default
            behavior = requirement.get("behavior", self._get_role_behavior(requirement["roleType"]))
            
            assignment = {
                "roleType": requirement["roleType"],
                "agentId": agent_id,
                "agentType": "dynamic",
                "name": requirement.get("name", f"{requirement['roleType'].title()}"),
                "context": requirement.get("context", ""),
                "expertise": requirement.get("expertise", ""),
                "behavior": behavior
            }
            
            dynamic_assignments.append(assignment)
            
            # Track allocation for cleanup
            if session_id not in self.allocated_agents:
                self.allocated_agents[session_id] = []
            self.allocated_agents[session_id].append(agent_id)
            
            logger.info(f"Allocated dynamic agent {agent_id} as {requirement['roleType']} ({requirement.get('name', 'Unnamed')})")
        
        logger.info(f"Successfully allocated {len(dynamic_assignments)} dynamic agents for session {session_id}")
        return dynamic_assignments
    
    def _get_role_behavior(self, role_type: str) -> Dict:
        """
        Get behavior profile for dynamic role type
        
        Requirements: 3.12
        """
        behaviors = {
            "witness": {
                "traits": ["observant", "factual", "nervous or confident"],
                "speaking_style": "descriptive and personal",
                "knowledge_scope": "limited to what they witnessed"
            },
            "medical_expert": {
                "traits": ["professional", "technical", "objective"],
                "speaking_style": "clinical and precise",
                "knowledge_scope": "medical findings and interpretations"
            },
            "victim": {
                "traits": ["emotional", "traumatized", "seeking justice"],
                "speaking_style": "personal and emotional",
                "knowledge_scope": "personal experience and impact"
            },
            "additional_investigator": {
                "traits": ["analytical", "thorough", "specialized"],
                "speaking_style": "technical and detailed",
                "knowledge_scope": "specific investigation area"
            }
        }
        return behaviors.get(role_type, {
            "traits": ["professional", "knowledgeable"],
            "speaking_style": "clear and informative",
            "knowledge_scope": "role-specific knowledge"
        })
    
    def release_agents(self, session_id: str):
        """
        Release dynamic agents after case completion
        Since we use stateless agent creation (unique IDs per session),
        we just need to clear the tracking data
        
        Requirements: 3.14
        """
        if session_id in self.allocated_agents:
            agent_count = len(self.allocated_agents[session_id])
            agent_ids = self.allocated_agents[session_id]
            
            # Clear allocation tracking
            del self.allocated_agents[session_id]
            
            logger.info(f"Released {agent_count} dynamic agents for session {session_id}: {agent_ids}")
            logger.info(f"Active sessions remaining: {len(self.allocated_agents)}")
        else:
            logger.warning(f"No agents found to release for session {session_id}")
    
    def get_pool_status(self) -> Dict:
        """Get current status of agent pool"""
        available_count = sum(1 for agent in self.dynamic_pool if agent["available"])
        allocated_count = len(self.dynamic_pool) - available_count
        
        return {
            "fixed_agents": len(self.fixed_agents),
            "dynamic_pool_size": len(self.dynamic_pool),
            "available_dynamic": available_count,
            "allocated_dynamic": allocated_count,
            "active_sessions": len(self.allocated_agents)
        }
