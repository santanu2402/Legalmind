"""Debate Manager - Orchestrates courtroom proceedings"""
import logging
import uuid
import asyncio
from datetime import datetime
from google.cloud import firestore, pubsub_v1
import os
from .fixed_agent import FixedAgent
from .dynamic_agent import DynamicAgent
from .legal_reference_engine import LegalReferenceEngine

logger = logging.getLogger(__name__)

class DebateManager:
    def __init__(self):
        self.db = firestore.Client()
        self.stages = ['opening', 'examination', 'cross', 'closing', 'verdict']
        self.legal_engine = LegalReferenceEngine()
        self.max_turns_per_stage = 10
        self.turn_timeout = 120  # 2 minutes
        
        # Pub/Sub for triggering video/report generation
        project_id = os.getenv('GCP_PROJECT_ID')
        self.publisher = pubsub_v1.PublisherClient() if project_id else None
        self.verdict_topic = os.getenv('PUBSUB_VERDICT_TOPIC', 'verdict-announced')
    
    async def start_debate(self, session_id: str, ws_manager):
        try:
            logger.info(f"Starting debate for session {session_id}")
            
            # Load agents and case data
            agents = await self._load_agents(session_id)
            logger.info(f"Loaded {len(agents)} agents: {list(agents.keys())}")
            
            case_data = await self._load_case_data(session_id)
            logger.info(f"Loaded case data with charges: {case_data.get('charges', [])}")
            
            # Get legal references
            charges = case_data.get('charges', [])
            jurisdiction = case_data.get('jurisdiction', 'india')
            legal_refs = await self.legal_engine.get_relevant_laws(charges, jurisdiction)
            logger.info(f"Retrieved {len(legal_refs)} legal references")
            
            # Run debate stages with legal context
            for stage in self.stages:
                logger.info(f"Starting stage: {stage}")
                try:
                    await self._run_stage(session_id, stage, agents, case_data, legal_refs, ws_manager)
                    logger.info(f"Completed stage: {stage}")
                except Exception as stage_error:
                    logger.error(f"Error in stage {stage}: {stage_error}", exc_info=True)
                    # Continue to next stage even if one fails
                    continue
            
            # Update status
            logger.info(f"All stages complete, updating status to VERDICT_ANNOUNCED")
            self.db.collection('sessions').document(session_id).update({
                'status': 'VERDICT_ANNOUNCED',
                'updatedAt': firestore.SERVER_TIMESTAMP
            })
            await ws_manager.broadcast(session_id, {'type': 'status_update', 'status': 'VERDICT_ANNOUNCED'})
            
            # Trigger video and report generation
            await self._trigger_output_generation(session_id)
            
            # Release dynamic agents back to pool
            await self._release_dynamic_agents(session_id)
            
            logger.info(f"Debate complete for session {session_id}")
            
        except Exception as e:
            logger.error(f"Debate error: {e}", exc_info=True)
            self.db.collection('sessions').document(session_id).update({'status': 'ERROR'})
            await ws_manager.broadcast(session_id, {'type': 'error', 'error': f'Debate failed: {str(e)}'})
    
    async def _load_agents(self, session_id: str):
        agents = {}
        # Load fixed agents
        roles_docs = self.db.collection('roles').where('sessionId', '==', session_id).stream()
        for doc in roles_docs:
            data = doc.to_dict()
            agents[data['roleType']] = FixedAgent(data['agentId'], data['name'], data['roleType'], data.get('personality', {}))
        
        # Load dynamic agents
        dynamic_docs = self.db.collection('dynamic_agent_allocations').where('sessionId', '==', session_id).stream()
        for doc in dynamic_docs:
            data = doc.to_dict()
            agent = DynamicAgent(data['agentId'])
            agent.assume_role(data['roleType'], data['context'], data.get('behavior', {}))
            agents[f"{data['roleType']}_{data['agentId']}"] = agent
        
        return agents
    
    async def _load_case_data(self, session_id: str):
        doc = self.db.collection('parsed_cases').document(session_id).get()
        return doc.to_dict() if doc.exists else {}
    
    async def _run_stage(self, session_id: str, stage: str, agents: dict, case_data: dict, legal_refs: list, ws_manager):
        history = []
        turn_count = 0
        
        # Broadcast stage start
        await ws_manager.broadcast(session_id, {'type': 'status_update', 'status': f'STAGE_{stage.upper()}'})
        
        # Opening Statements: Prosecutor → Defense
        if stage == 'opening':
            for role in ['prosecutor', 'defense']:
                if role in agents and turn_count < self.max_turns_per_stage:
                    try:
                        logger.info(f"Generating {role} opening statement")
                        msg = await self._generate_message(session_id, agents[role], stage, history, case_data, legal_refs)
                        await self._broadcast_message(session_id, msg, ws_manager)
                        history.append(msg)
                        turn_count += 1
                        await asyncio.sleep(2)  # Small delay between messages
                    except Exception as e:
                        logger.error(f"Error generating {role} message: {e}", exc_info=True)
        
        # Examination: Prosecutor questions witnesses (Interactive Q&A)
        elif stage == 'examination':
            # Get all witness and expert agents
            witness_agents = [(key, agent) for key, agent in agents.items() 
                            if 'witness' in key.lower() or 'expert' in key.lower() or 'victim' in key.lower()]
            
            if 'prosecutor' in agents and witness_agents:
                for key, witness_agent in witness_agents:
                    if turn_count >= self.max_turns_per_stage:
                        break
                    
                    try:
                        # Prosecutor asks questions
                        logger.info(f"Prosecutor examining {key}")
                        prosecutor_msg = await self._generate_message(
                            session_id, agents['prosecutor'], stage, history, case_data, legal_refs
                        )
                        await self._broadcast_message(session_id, prosecutor_msg, ws_manager)
                        history.append(prosecutor_msg)
                        turn_count += 1
                        await asyncio.sleep(3)
                        
                        # Witness responds
                        logger.info(f"{key} providing testimony")
                        witness_msg = await self._generate_message(
                            session_id, witness_agent, stage, history, case_data, legal_refs
                        )
                        await self._broadcast_message(session_id, witness_msg, ws_manager)
                        history.append(witness_msg)
                        turn_count += 1
                        await asyncio.sleep(3)
                        
                    except Exception as e:
                        logger.error(f"Error in examination of {key}: {e}", exc_info=True)
                
                logger.info(f"Examination stage: {len(witness_agents)} witnesses examined")
            else:
                logger.warning("No prosecutor or witnesses available for examination stage")
        
        # Cross-Examination: Defense challenges witnesses (Interactive Q&A)
        elif stage == 'cross':
            # Get all witness and expert agents
            witness_agents = [(key, agent) for key, agent in agents.items() 
                            if 'witness' in key.lower() or 'expert' in key.lower() or 'victim' in key.lower()]
            
            if 'defense' in agents and witness_agents:
                for key, witness_agent in witness_agents:
                    if turn_count >= self.max_turns_per_stage:
                        break
                    
                    try:
                        # Defense challenges witness
                        logger.info(f"Defense cross-examining {key}")
                        defense_msg = await self._generate_message(
                            session_id, agents['defense'], stage, history, case_data, legal_refs
                        )
                        await self._broadcast_message(session_id, defense_msg, ws_manager)
                        history.append(defense_msg)
                        turn_count += 1
                        await asyncio.sleep(3)
                        
                        # Witness responds to cross-examination
                        logger.info(f"{key} responding to cross-examination")
                        witness_msg = await self._generate_message(
                            session_id, witness_agent, stage, history, case_data, legal_refs
                        )
                        await self._broadcast_message(session_id, witness_msg, ws_manager)
                        history.append(witness_msg)
                        turn_count += 1
                        await asyncio.sleep(3)
                        
                    except Exception as e:
                        logger.error(f"Error in cross-examination of {key}: {e}", exc_info=True)
                
                logger.info(f"Cross-examination stage: {len(witness_agents)} witnesses cross-examined")
            else:
                logger.warning("No defense attorney or witnesses available for cross-examination stage")
        
        # Closing Arguments: Prosecutor → Defense
        elif stage == 'closing':
            for role in ['prosecutor', 'defense']:
                if role in agents and turn_count < self.max_turns_per_stage:
                    try:
                        logger.info(f"Generating {role} closing argument")
                        msg = await self._generate_message(session_id, agents[role], stage, history, case_data, legal_refs)
                        await self._broadcast_message(session_id, msg, ws_manager)
                        history.append(msg)
                        turn_count += 1
                        await asyncio.sleep(2)
                    except Exception as e:
                        logger.error(f"Error generating {role} closing: {e}", exc_info=True)
        
        # Verdict: Judge delivers final decision
        elif stage == 'verdict':
            if 'judge' in agents:
                try:
                    logger.info("Judge delivering verdict")
                    # Get all messages for context
                    all_messages = self.db.collection('messages').where('sessionId', '==', session_id).stream()
                    full_history = [msg.to_dict() for msg in all_messages]
                    
                    msg = await self._generate_verdict(session_id, agents['judge'], full_history, case_data, legal_refs)
                    await self._broadcast_message(session_id, msg, ws_manager)
                except Exception as e:
                    logger.error(f"Error generating verdict: {e}", exc_info=True)
        
        logger.info(f"Stage {stage} completed with {turn_count} turns")
    
    async def _generate_message(self, session_id: str, agent, stage: str, history: list, case_data: dict, legal_refs: list):
        try:
            response = await agent.generate_response(session_id, stage, history, case_data, legal_refs)
            
            msg = {
                'id': str(uuid.uuid4()),
                'sessionId': session_id,
                'agentId': agent.agent_id,
                'agentRole': agent.role_type if hasattr(agent, 'role_type') else agent.current_role,
                'agentName': agent.name if hasattr(agent, 'name') else agent.current_role,
                'content': response['content'],
                'tone': response['tone'],
                'emotion': response['emotion'],
                'timestamp': datetime.utcnow(),
                'stage': stage
            }
            
            # Store in Firestore
            self.db.collection('messages').add(msg)
            logger.info(f"Generated message from {msg['agentName']} for stage {stage}")
            return msg
        except Exception as e:
            logger.error(f"Error generating message: {e}", exc_info=True)
            # Return a fallback message
            agent_name = agent.name if hasattr(agent, 'name') else 'Agent'
            agent_role = agent.role_type if hasattr(agent, 'role_type') else agent.current_role if hasattr(agent, 'current_role') else 'unknown'
            
            fallback_msg = {
                'id': str(uuid.uuid4()),
                'sessionId': session_id,
                'agentId': agent.agent_id,
                'agentRole': agent_role,
                'agentName': agent_name,
                'content': f"[{agent_name}] I am ready to proceed with the {stage} phase of this trial.",
                'tone': 'neutral',
                'emotion': 'calm',
                'timestamp': datetime.utcnow(),
                'stage': stage
            }
            self.db.collection('messages').add(fallback_msg)
            return fallback_msg
    
    async def _broadcast_message(self, session_id: str, msg: dict, ws_manager):
        # Convert timestamp to ISO string for JSON serialization
        broadcast_msg = msg.copy()
        if 'timestamp' in broadcast_msg and broadcast_msg['timestamp']:
            broadcast_msg['timestamp'] = broadcast_msg['timestamp'].isoformat()
        await ws_manager.broadcast(session_id, {'type': 'agent_message', 'message': broadcast_msg})
    
    async def _generate_verdict(self, session_id: str, judge_agent, history: list, case_data: dict, legal_refs: list):
        """Generate comprehensive verdict with legal citations"""
        # Build verdict context
        charges = case_data.get('charges', [])
        evidence = case_data.get('evidence', [])
        
        # Extract key arguments from history
        prosecutor_args = [msg['content'] for msg in history if msg.get('agentRole') == 'prosecutor']
        defense_args = [msg['content'] for msg in history if msg.get('agentRole') == 'defense']
        
        verdict_context = {
            'charges': charges,
            'evidence': evidence,
            'prosecutor_arguments': prosecutor_args[-3:],  # Last 3 arguments
            'defense_arguments': defense_args[-3:],
            'legal_references': legal_refs
        }
        
        response = await judge_agent.generate_response(session_id, 'verdict', history, verdict_context, legal_refs)
        
        # Add legal citations to verdict
        citations = [{'jurisdiction': ref['jurisdiction'], 'section': ref['section'], 'description': ref.get('title', '')} 
                    for ref in legal_refs[:3]]
        
        msg = {
            'id': str(uuid.uuid4()),
            'sessionId': session_id,
            'agentId': judge_agent.agent_id,
            'agentRole': 'judge',
            'agentName': judge_agent.name,
            'content': response['content'],
            'tone': 'authoritative',
            'emotion': 'solemn',
            'timestamp': datetime.utcnow(),
            'stage': 'verdict',
            'legalCitations': citations
        }
        
        # Store in Firestore
        self.db.collection('messages').add(msg)
        return msg
    
    async def _trigger_output_generation(self, session_id: str):
        """Trigger video and report generation via direct API calls"""
        try:
            import httpx
            
            # Get service URLs
            video_url = os.getenv('VIDEO_GENERATOR_URL', 'https://video-generator-etgrm7uwsa-uc.a.run.app')
            report_url = os.getenv('REPORT_GENERATOR_URL', 'https://report-generator-etgrm7uwsa-uc.a.run.app')
            
            logger.info(f"Triggering video and report generation for session {session_id}")
            
            # Initialize outputs document
            self.db.collection('outputs').document(session_id).set({
                'sessionId': session_id,
                'videoStatus': 'generating',
                'pdfStatus': 'generating',
                'videoProgress': 0,
                'pdfProgress': 0,
                'videoUrl': None,
                'pdfUrl': None
            }, merge=True)
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Trigger video generation (fire and forget)
                try:
                    await client.post(
                        f"{video_url}/generate-video",
                        json={'sessionId': session_id}
                    )
                    logger.info(f"Triggered video generation for session {session_id}")
                except Exception as e:
                    logger.error(f"Error triggering video generation: {e}")
                
                # Trigger report generation (fire and forget)
                try:
                    await client.post(
                        f"{report_url}/generate-report",
                        json={'sessionId': session_id}
                    )
                    logger.info(f"Triggered report generation for session {session_id}")
                except Exception as e:
                    logger.error(f"Error triggering report generation: {e}")
            
            logger.info(f"Output generation triggered for session {session_id}")
            
        except Exception as e:
            logger.error(f"Error triggering output generation: {e}", exc_info=True)
    
    async def _release_dynamic_agents(self, session_id: str):
        """Release dynamic agents back to pool after debate completion"""
        try:
            import httpx
            role_assignment_url = os.getenv('ROLE_ASSIGNMENT_URL', 'https://role-assignment-etgrm7uwsa-uc.a.run.app')
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{role_assignment_url}/release-agents/{session_id}",
                    timeout=30.0
                )
                if response.status_code == 200:
                    logger.info(f"Successfully released dynamic agents for session {session_id}")
                else:
                    logger.warning(f"Failed to release agents: {response.status_code} - {response.text}")
        except Exception as e:
            logger.error(f"Error releasing dynamic agents: {e}")
            # Don't fail the debate if agent release fails
