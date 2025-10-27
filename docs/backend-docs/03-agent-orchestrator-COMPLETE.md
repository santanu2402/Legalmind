# Agent Orchestrator Service - Complete Documentation

## Table of Contents
1. [Overview](#overview)
2. [Service Information](#service-information)
3. [Objective](#objective)
4. [High-Level Architecture](#high-level-architecture)
5. [Detailed Workflow](#detailed-workflow)
6. [Components](#components)
7. [5-Stage Debate System](#5-stage-debate-system)
8. [Agent Management](#agent-management)
9. [WebSocket Communication](#websocket-communication)
10. [Legal Reference Integration](#legal-reference-integration)
11. [Auto-Trigger System](#auto-trigger-system)
12. [API Endpoints](#api-endpoints)
13. [Data Models](#data-models)
14. [Error Handling](#error-handling)
15. [Performance Metrics](#performance-metrics)
16. [Configuration](#configuration)
17. [Testing](#testing)
18. [Deployment](#deployment)
19. [Troubleshooting](#troubleshooting)

---

## Overview

The Agent Orchestrator is the heart of the LegalMind courtroom simulation system. It coordinates multi-agent debates through a structured 5-stage courtroom procedure, manages turn-taking between AI agents, integrates legal references from BigQuery, broadcasts real-time updates via WebSocket, and automatically triggers video/report generation after verdict.

**Key Capabilities:**
- Multi-agent coordination (fixed + dynamic agents)
- 5-stage courtroom debate procedure (opening, examination, cross, closing, verdict)
- Real-time WebSocket broadcasting to frontend
- Legal reference integration from BigQuery
- Turn management and timing control
- Verdict generation with legal citations
- Auto-trigger output generation (video + PDF)
- Agent pool management and cleanup
- Retry logic with exponential backoff
- Comprehensive error handling

---

## Service Information

| Property | Value |
|----------|-------|
| **Service Name** | Agent Orchestrator |
| **URL (Production)** | https://agent-orchestrator-201655262895.us-central1.run.app |
| **Port** | 8003 |
| **Framework** | FastAPI (Python) |
| **AI Models** | Gemini 2.5 Pro (complex roles), Gemini 2.5 Flash (simple roles) |
| **Avg Debate Duration** | 2-5 minutes (all 5 stages) |
| **Max Turns Per Stage** | 10 turns |
| **Turn Timeout** | 120 seconds |
| **WebSocket Support** | Yes (real-time streaming) |
| **Version** | 1.0.0 |

---

## Objective

Orchestrate realistic courtroom debates through AI agents:

1. **Agent Coordination**: Manage fixed agents (Judge, Prosecutor, Defense) and dynamic agents (Witnesses, Experts, Victims)
2. **Debate Flow**: Execute 5-stage courtroom procedure with proper turn-taking
3. **Turn Management**: Control speaking order, timing, and stage transitions
4. **Legal Integration**: Provide relevant legal references to agents from BigQuery
5. **Real-Time Updates**: Broadcast all messages via WebSocket to frontend
6. **Verdict Generation**: Coordinate judge's final decision with legal citations
7. **Output Triggering**: Auto-start video and report generation after verdict
8. **Resource Management**: Release dynamic agents back to pool after completion

---

## High-Level Architecture

### System Context Diagram

```mermaid
graph TB
    subgraph "External Systems"
        RA[Role Assignment<br/>Service]
        FE[Frontend<br/>WebSocket Client]
        BQ[BigQuery<br/>Legal Database]
        FS[Firestore<br/>Database]
        VG[Video Generator<br/>Service]
        RG[Report Generator<br/>Service]
        GM[Gemini API<br/>2.5 Pro & Flash]
    end
    
    subgraph "Agent Orchestrator Service"
        direction TB
        API[FastAPI Server<br/>Port 8003]
        
        subgraph "Core Components"
            DM[Debate Manager<br/>Coordination Logic]
            WSM[WebSocket Manager<br/>Real-time Broadcast]
            LRE[Legal Reference Engine<br/>BigQuery Integration]
        end
        
        subgraph "Agent System"
            FA[Fixed Agents<br/>Judge, Prosecutor, Defense]
            DA[Dynamic Agents<br/>Witnesses, Experts, Victims]
            RH[Retry Handler<br/>Error Recovery]
        end
    end
    
    RA -->|POST /start-debate| API
    API --> DM
    DM --> FA
    DM --> DA
    FA --> RH
    DA --> RH
    FA <-->|Generate Content| GM
    DA <-->|Generate Content| GM
    DM --> LRE
    LRE <-->|Query Laws| BQ
    DM --> WSM
    WSM <-->|WebSocket| FE
    DM <-->|Store/Retrieve| FS
    DM -->|Auto-trigger| VG
    DM -->|Auto-trigger| RG
    DM -->|Release Agents| RA
    
    style API fill:#4A90E2,color:#fff
    style DM fill:#50C878,color:#fff
    style WSM fill:#9B59B6,color:#fff
    style LRE fill:#FFD700,color:#000
    style FA fill:#E74C3C,color:#fff
    style DA fill:#3498DB,color:#fff
```

### Component Architecture

```mermaid
graph TB
    subgraph "Agent Orchestrator Components"
        M[main.py<br/>FastAPI App<br/>Entry Point]
        
        subgraph "Managers"
            DM[DebateManager<br/>Debate Coordination<br/>Stage Execution]
            WSM[WebSocketManager<br/>Real-time Broadcast<br/>Connection Management]
        end
        
        subgraph "Agents"
            FA[FixedAgent<br/>Permanent Roles<br/>Gemini 2.5 Pro/Flash]
            DA[DynamicAgent<br/>Flexible Roles<br/>Gemini 2.5 Flash]
        end
        
        subgraph "Support Services"
            LRE[LegalReferenceEngine<br/>BigQuery Queries<br/>Law Retrieval]
            RH[RetryHandler<br/>Error Recovery<br/>Exponential Backoff]
        end
        
        subgraph "Client Services"
            FC[Firestore Client<br/>Database Operations]
            HC[HTTP Client<br/>Service Communication]
        end
    end
    
    M --> DM
    M --> WSM
    DM --> FA
    DM --> DA
    DM --> LRE
    DM --> FC
    DM --> HC
    FA --> RH
    DA --> RH
    
    style M fill:#4A90E2
    style DM fill:#50C878
    style WSM fill:#9B59B6
    style LRE fill:#FFD700
    style FA fill:#E74C3C
    style DA fill:#3498DB
```

---

## Detailed Workflow

### Complete Debate Orchestration Flow

```mermaid
sequenceDiagram
    autonumber
    participant RA as Role Assignment
    participant AO as Agent Orchestrator
    participant DM as Debate Manager
    participant FS as Firestore
    participant LRE as Legal Reference Engine
    participant BQ as BigQuery
    participant FA as Fixed Agents
    participant DA as Dynamic Agents
    participant GM as Gemini API
    participant WSM as WebSocket Manager
    participant FE as Frontend
    participant VG as Video Generator
    participant RG as Report Generator
    
    Note over RA,RG: Phase 1: Initialization & Setup
    RA->>AO: POST /start-debate<br/>{sessionId}
    activate AO
    AO->>DM: start_debate(sessionId, ws_manager)
    activate DM
    
    DM->>FS: Load fixed agents<br/>roles collection
    FS-->>DM: Judge, Prosecutor, Defense,<br/>Accused, Investigator
    DM->>DM: Initialize FixedAgent instances<br/>with personalities
    
    DM->>FS: Load dynamic agents<br/>dynamic_agent_allocations
    FS-->>DM: Witnesses, Experts, Victims<br/>with assigned roles
    DM->>DM: Initialize DynamicAgent instances<br/>assume_role()
    
    DM->>FS: Load case data<br/>parsed_cases collection
    FS-->>DM: {charges, evidence, entities,<br/>timeline, jurisdiction}
    
    Note over DM,BQ: Phase 2: Legal Research
    DM->>LRE: get_relevant_laws(charges, jurisdiction)
    activate LRE
    LRE->>BQ: Query IPC/US Code sections
    Note over BQ: SELECT section_number, title,<br/>description, penalty<br/>FROM ipc_sections<br/>WHERE description LIKE '%charge%'
    BQ-->>LRE: Legal sections array
    LRE->>LRE: Format for agent prompts
    LRE-->>DM: [{section, title, description, penalty}, ...]
    deactivate LRE
    
    Note over DM,FE: Phase 3: Stage 1 - Opening Statements
    DM->>WSM: broadcast(STAGE_OPENING)
    WSM->>FE: WebSocket: Stage update
    
    DM->>FA: prosecutor.generate_response(<br/>"opening", history, case_data, legal_refs)
    activate FA
    FA->>FA: Build context-aware prompt<br/>with personality traits
    FA->>GM: generate_content(prompt)<br/>Model: gemini-2.5-pro
    GM-->>FA: Response text
    FA->>FA: Add tone & emotion
    FA-->>DM: {content, tone, emotion}
    deactivate FA
    
    DM->>FS: Store message<br/>messages collection
    DM->>WSM: broadcast(agent_message)
    WSM->>FE: WebSocket: Prosecutor message
    
    DM->>FA: defense.generate_response(<br/>"opening", history, case_data, legal_refs)
    activate FA
    FA->>GM: generate_content(prompt)<br/>Model: gemini-2.5-pro
    GM-->>FA: Response text
    FA-->>DM: {content, tone, emotion}
    deactivate FA
    
    DM->>FS: Store message
    DM->>WSM: broadcast(agent_message)
    WSM->>FE: WebSocket: Defense message
    
    Note over DM,FE: Phase 4: Stage 2 - Examination (Interactive Q&A)
    DM->>WSM: broadcast(STAGE_EXAMINATION)
    WSM->>FE: WebSocket: Stage update
    
    loop For each witness/expert (max 10 turns)
        DM->>FA: prosecutor.generate_response(<br/>"examination", history, case_data, legal_refs)
        FA->>GM: generate_content(question_prompt)
        GM-->>FA: Question for witness
        FA-->>DM: Prosecutor question
        DM->>WSM: broadcast(prosecutor_message)
        WSM->>FE: WebSocket: Prosecutor question
        
        DM->>DA: witness.generate_response(<br/>"examination", history, case_data)
        activate DA
        DA->>DA: Build witness-specific prompt<br/>with role context
        DA->>GM: generate_content(prompt)<br/>Model: gemini-2.5-flash
        GM-->>DA: Testimony
        DA-->>DM: Witness testimony
        deactivate DA
        DM->>WSM: broadcast(witness_message)
        WSM->>FE: WebSocket: Witness testimony
    end
    
    Note over DM,FE: Phase 5: Stage 3 - Cross-Examination
    DM->>WSM: broadcast(STAGE_CROSS)
    WSM->>FE: WebSocket: Stage update
    
    loop For each witness/expert (max 10 turns)
        DM->>FA: defense.generate_response(<br/>"cross", history, case_data, legal_refs)
        FA->>GM: generate_content(challenge_prompt)
        GM-->>FA: Challenge question
        FA-->>DM: Defense challenge
        DM->>WSM: broadcast(defense_message)
        WSM->>FE: WebSocket: Defense challenge
        
        DM->>DA: witness.generate_response(<br/>"cross", history, case_data)
        DA->>GM: generate_content(response_prompt)
        GM-->>DA: Response to challenge
        DA-->>DM: Witness response
        DM->>WSM: broadcast(witness_message)
        WSM->>FE: WebSocket: Witness response
    end
    
    Note over DM,FE: Phase 6: Stage 4 - Closing Arguments
    DM->>WSM: broadcast(STAGE_CLOSING)
    WSM->>FE: WebSocket: Stage update
    
    DM->>FA: prosecutor.generate_response(<br/>"closing", full_history, case_data, legal_refs)
    FA->>GM: generate_content(closing_prompt)
    GM-->>FA: Final argument
    FA-->>DM: Prosecutor closing
    DM->>WSM: broadcast(prosecutor_message)
    WSM->>FE: WebSocket: Prosecutor closing
    
    DM->>FA: defense.generate_response(<br/>"closing", full_history, case_data, legal_refs)
    FA->>GM: generate_content(closing_prompt)
    GM-->>FA: Final argument
    FA-->>DM: Defense closing
    DM->>WSM: broadcast(defense_message)
    WSM->>FE: WebSocket: Defense closing
    
    Note over DM,FE: Phase 7: Stage 5 - Verdict
    DM->>WSM: broadcast(STAGE_VERDICT)
    WSM->>FE: WebSocket: Stage update
    
    DM->>FS: Fetch all messages<br/>for complete transcript
    FS-->>DM: Complete message history
    
    DM->>DM: Extract prosecutor arguments<br/>(last 3 messages)
    DM->>DM: Extract defense arguments<br/>(last 3 messages)
    DM->>DM: Compile verdict context<br/>with all evidence
    
    DM->>FA: judge.generate_response(<br/>"verdict", full_history, verdict_context, legal_refs)
    activate FA
    FA->>FA: Build comprehensive verdict prompt<br/>with all case details
    FA->>GM: generate_content(verdict_prompt)<br/>Model: gemini-2.5-pro<br/>Extended context
    GM-->>FA: Detailed verdict with reasoning
    FA-->>DM: Verdict content
    deactivate FA
    
    DM->>DM: Add legal citations<br/>from legal_refs
    DM->>FS: Store verdict message<br/>with citations
    DM->>WSM: broadcast(verdict_message)
    WSM->>FE: WebSocket: Verdict with citations
    
    Note over DM,FS: Phase 8: Status Update
    DM->>FS: Update session status<br/>VERDICT_ANNOUNCED
    DM->>WSM: broadcast(status_update)
    WSM->>FE: WebSocket: Status update
    
    Note over DM,RG: Phase 9: Auto-Trigger Outputs
    par Trigger Video Generation
        DM->>VG: POST /generate-video<br/>{sessionId}
        Note over VG: Generates 8-second<br/>verdict video<br/>in background
    and Trigger Report Generation
        DM->>RG: POST /generate-report<br/>{sessionId}
        Note over RG: Generates PDF<br/>report<br/>in background
    end
    
    DM->>FS: Initialize outputs document<br/>videoStatus: generating<br/>pdfStatus: generating
    
    Note over DM,RA: Phase 10: Cleanup
    DM->>RA: POST /release-agents/{sessionId}
    Note over RA: Returns dynamic agents<br/>to pool for reuse
    
    DM-->>AO: Debate complete
    deactivate DM
    AO-->>RA: 200 OK {sessionId, status}
    deactivate AO
```



---

## Components

### 1. Debate Manager

**Purpose**: Core orchestration logic for courtroom debates

**File**: `backend/agent-orchestrator/services/debate_manager.py`

**Responsibilities**:
- Load fixed and dynamic agents from Firestore
- Load case data and context
- Fetch relevant legal references from BigQuery
- Execute 5-stage debate flow with proper turn-taking
- Manage message generation and broadcasting
- Handle stage transitions and timing
- Generate comprehensive verdict with citations
- Trigger output generation (video + PDF)
- Release dynamic agents after completion
- Error handling and fallback responses

**Key Attributes**:
```python
class DebateManager:
    db: firestore.Client              # Firestore database client
    stages: List[str]                 # ['opening', 'examination', 'cross', 'closing', 'verdict']
    legal_engine: LegalReferenceEngine  # Legal reference retrieval
    max_turns_per_stage: int          # 10 turns maximum
    turn_timeout: int                 # 120 seconds per turn
    publisher: pubsub_v1.PublisherClient  # Pub/Sub for triggers
    verdict_topic: str                # Topic for verdict events
```

**Key Methods**:

```python
async def start_debate(self, session_id: str, ws_manager):
    """
    Main orchestration method - runs complete 5-stage debate
    
    Flow:
    1. Load agents (fixed + dynamic)
    2. Load case data
    3. Get legal references
    4. Execute each stage sequentially
    5. Update session status
    6. Trigger output generation
    7. Release dynamic agents
    
    Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8
    """
    try:
        # Load agents and case data
        agents = await self._load_agents(session_id)
        case_data = await self._load_case_data(session_id)
        legal_refs = await self.legal_engine.get_relevant_laws(
            case_data.get('charges', []),
            case_data.get('jurisdiction', 'india')
        )
        
        # Run all 5 stages
        for stage in self.stages:
            await self._run_stage(session_id, stage, agents, case_data, legal_refs, ws_manager)
        
        # Update status
        self.db.collection('sessions').document(session_id).update({
            'status': 'VERDICT_ANNOUNCED',
            'updatedAt': firestore.SERVER_TIMESTAMP
        })
        
        # Trigger outputs
        await self._trigger_output_generation(session_id)
        
        # Cleanup
        await self._release_dynamic_agents(session_id)
        
    except Exception as e:
        logger.error(f"Debate error: {e}", exc_info=True)
        self.db.collection('sessions').document(session_id).update({'status': 'ERROR'})
        await ws_manager.broadcast(session_id, {'type': 'error', 'error': str(e)})
```

```python
async def _load_agents(self, session_id: str) -> Dict[str, Agent]:
    """
    Load all agents for this session
    
    Returns:
    - Fixed agents: {roleType: FixedAgent}
    - Dynamic agents: {roleType_agentId: DynamicAgent}
    
    Requirements: 7.1
    """
    agents = {}
    
    # Load fixed agents from roles collection
    roles_docs = self.db.collection('roles').where('sessionId', '==', session_id).stream()
    for doc in roles_docs:
        data = doc.to_dict()
        agents[data['roleType']] = FixedAgent(
            data['agentId'],
            data['name'],
            data['roleType'],
            data.get('personality', {})
        )
    
    # Load dynamic agents from allocations
    dynamic_docs = self.db.collection('dynamic_agent_allocations').where('sessionId', '==', session_id).stream()
    for doc in dynamic_docs:
        data = doc.to_dict()
        agent = DynamicAgent(data['agentId'])
        agent.assume_role(data['roleType'], data['context'], data.get('behavior', {}))
        agents[f"{data['roleType']}_{data['agentId']}"] = agent
    
    return agents
```

```python
async def _run_stage(self, session_id: str, stage: str, agents: dict, case_data: dict, legal_refs: list, ws_manager):
    """
    Execute a single debate stage
    
    Stage-specific logic:
    - opening: Prosecutor → Defense (2 turns)
    - examination: Prosecutor questions witnesses (2-10 turns, interactive Q&A)
    - cross: Defense challenges witnesses (2-10 turns, interactive Q&A)
    - closing: Prosecutor → Defense (2 turns)
    - verdict: Judge only (1 turn)
    
    Requirements: 7.2, 7.3, 7.4, 7.5, 7.6
    """
    history = []
    turn_count = 0
    
    # Broadcast stage start
    await ws_manager.broadcast(session_id, {
        'type': 'status_update',
        'status': f'STAGE_{stage.upper()}'
    })
    
    if stage == 'opening':
        # Opening Statements: Prosecutor → Defense
        for role in ['prosecutor', 'defense']:
            if role in agents and turn_count < self.max_turns_per_stage:
                msg = await self._generate_message(session_id, agents[role], stage, history, case_data, legal_refs)
                await self._broadcast_message(session_id, msg, ws_manager)
                history.append(msg)
                turn_count += 1
                await asyncio.sleep(2)
    
    elif stage == 'examination':
        # Examination: Prosecutor questions witnesses (Interactive Q&A)
        witness_agents = [(key, agent) for key, agent in agents.items() 
                         if 'witness' in key.lower() or 'expert' in key.lower() or 'victim' in key.lower()]
        
        if 'prosecutor' in agents and witness_agents:
            for key, witness_agent in witness_agents:
                if turn_count >= self.max_turns_per_stage:
                    break
                
                # Prosecutor asks question
                prosecutor_msg = await self._generate_message(
                    session_id, agents['prosecutor'], stage, history, case_data, legal_refs
                )
                await self._broadcast_message(session_id, prosecutor_msg, ws_manager)
                history.append(prosecutor_msg)
                turn_count += 1
                await asyncio.sleep(3)
                
                # Witness responds
                witness_msg = await self._generate_message(
                    session_id, witness_agent, stage, history, case_data, legal_refs
                )
                await self._broadcast_message(session_id, witness_msg, ws_manager)
                history.append(witness_msg)
                turn_count += 1
                await asyncio.sleep(3)
    
    elif stage == 'cross':
        # Cross-Examination: Defense challenges witnesses (Interactive Q&A)
        witness_agents = [(key, agent) for key, agent in agents.items() 
                         if 'witness' in key.lower() or 'expert' in key.lower() or 'victim' in key.lower()]
        
        if 'defense' in agents and witness_agents:
            for key, witness_agent in witness_agents:
                if turn_count >= self.max_turns_per_stage:
                    break
                
                # Defense challenges
                defense_msg = await self._generate_message(
                    session_id, agents['defense'], stage, history, case_data, legal_refs
                )
                await self._broadcast_message(session_id, defense_msg, ws_manager)
                history.append(defense_msg)
                turn_count += 1
                await asyncio.sleep(3)
                
                # Witness responds
                witness_msg = await self._generate_message(
                    session_id, witness_agent, stage, history, case_data, legal_refs
                )
                await self._broadcast_message(session_id, witness_msg, ws_manager)
                history.append(witness_msg)
                turn_count += 1
                await asyncio.sleep(3)
    
    elif stage == 'closing':
        # Closing Arguments: Prosecutor → Defense
        for role in ['prosecutor', 'defense']:
            if role in agents and turn_count < self.max_turns_per_stage:
                msg = await self._generate_message(session_id, agents[role], stage, history, case_data, legal_refs)
                await self._broadcast_message(session_id, msg, ws_manager)
                history.append(msg)
                turn_count += 1
                await asyncio.sleep(2)
    
    elif stage == 'verdict':
        # Verdict: Judge delivers final decision
        if 'judge' in agents:
            all_messages = self.db.collection('messages').where('sessionId', '==', session_id).stream()
            full_history = [msg.to_dict() for msg in all_messages]
            
            msg = await self._generate_verdict(session_id, agents['judge'], full_history, case_data, legal_refs)
            await self._broadcast_message(session_id, msg, ws_manager)
```

```python
async def _generate_verdict(self, session_id: str, judge_agent, history: list, case_data: dict, legal_refs: list):
    """
    Generate comprehensive verdict with legal citations
    
    Requirements: 7.6
    """
    # Build verdict context
    charges = case_data.get('charges', [])
    evidence = case_data.get('evidence', [])
    
    # Extract key arguments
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
    
    # Add legal citations
    citations = [
        {
            'jurisdiction': ref['jurisdiction'],
            'section': ref['section'],
            'description': ref.get('title', '')
        }
        for ref in legal_refs[:3]
    ]
    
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
    
    self.db.collection('messages').add(msg)
    return msg
```

```python
async def _trigger_output_generation(self, session_id: str):
    """
    Trigger video and report generation via direct API calls
    
    Requirements: 7.7
    """
    try:
        import httpx
        
        video_url = os.getenv('VIDEO_GENERATOR_URL', 'https://video-generator-etgrm7uwsa-uc.a.run.app')
        report_url = os.getenv('REPORT_GENERATOR_URL', 'https://report-generator-etgrm7uwsa-uc.a.run.app')
        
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
            # Trigger both concurrently (fire and forget)
            await client.post(f"{video_url}/generate-video", json={'sessionId': session_id})
            await client.post(f"{report_url}/generate-report", json={'sessionId': session_id})
        
        logger.info(f"Output generation triggered for session {session_id}")
        
    except Exception as e:
        logger.error(f"Error triggering output generation: {e}", exc_info=True)
```

```python
async def _release_dynamic_agents(self, session_id: str):
    """
    Release dynamic agents back to pool after debate completion
    
    Requirements: 7.8
    """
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
                logger.warning(f"Failed to release agents: {response.status_code}")
    except Exception as e:
        logger.error(f"Error releasing dynamic agents: {e}")
```

---

### 2. Fixed Agent

**Purpose**: Permanent AI agents with consistent personalities (Judge, Prosecutor, Defense, Accused, Investigator)

**File**: `backend/agent-orchestrator/services/fixed_agent.py`

**Model Selection Strategy**:
- **Complex Roles** (Judge, Prosecutor, Defense): Use Gemini 2.5 Pro for advanced legal reasoning
- **Simple Roles** (Accused, Witness, Investigator): Use Gemini 2.5 Flash for faster, cost-effective responses

**Key Attributes**:
```python
class FixedAgent:
    agent_id: str                     # Unique agent identifier
    name: str                         # Agent name (e.g., "Judge Anderson")
    role_type: str                    # Role type (judge, prosecutor, defense, etc.)
    personality: dict                 # Personality traits and speaking style
    client: genai.Client              # Gemini API client
    model_name: str                   # gemini-2.5-pro or gemini-2.5-flash
    
    COMPLEX_ROLES = ['judge', 'prosecutor', 'defense']
    SIMPLE_ROLES = ['accused', 'witness', 'investigator']
```

**Initialization**:
```python
def __init__(self, agent_id: str, name: str, role_type: str, personality: dict):
    self.agent_id = agent_id
    self.name = name
    self.role_type = role_type
    self.personality = personality
    
    api_key = os.getenv('GEMINI_API_KEY')
    self.client = genai.Client(api_key=api_key)
    
    # Select model based on role complexity
    if role_type.lower() in self.COMPLEX_ROLES:
        self.model_name = 'gemini-2.5-pro'
    else:
        self.model_name = 'gemini-2.5-flash'
    
    logger.info(f"Agent {name} ({role_type}) using model: {self.model_name}")
```

**Key Methods**:

```python
async def generate_response(self, session_id: str, stage: str, history: list, case_context: dict, legal_refs: list = None):
    """
    Generate context-aware response with retry logic
    
    Requirements: 7.8
    """
    # Build context-aware prompt
    recent_history = history[-3:] if history else []
    history_text = "\n".join([
        f"{h.get('agentName', 'Agent')}: {h.get('content', '')}"
        for h in recent_history
    ])
    
    legal_context = ""
    if legal_refs:
        legal_context = "\n".join([
            f"- {ref.get('section', '')}: {ref.get('title', '')}"
            for ref in legal_refs[:3]
        ])
    
    prompt = f"""You are {self.name}, a {self.role_type} in a courtroom trial.

Your Personality: {self.personality.get('traits', [])}
Speaking Style: {self.personality.get('speaking_style', 'professional')}

Case Details:
- Charges: {', '.join(case_context.get('charges', ['Unknown']))}
- Stage: {stage.upper()}

Legal References Available:
{legal_context if legal_context else 'None'}

Recent Courtroom Exchange:
{history_text if history_text else 'Trial is beginning'}

As {self.name}, provide your {stage} statement. Be professional, stay in character, and reference legal codes when appropriate. Respond in 2-4 sentences."""
    
    try:
        content = await self._call_gemini(prompt)
        return {
            "content": content,
            "tone": self._get_tone(),
            "emotion": self._get_emotion()
        }
    except Exception as e:
        logger.error(f"Error generating response after retries: {e}")
        # Fallback response
        return {
            "content": f"[{self.name}] I am ready to proceed with the {stage} phase of this trial.",
            "tone": self._get_tone(),
            "emotion": "calm"
        }
```

```python
@with_retry(max_retries=3, base_delay=1.0)
async def _call_gemini(self, prompt_text: str) -> str:
    """
    Call Gemini API with retry logic using unified client
    
    Retry Strategy:
    - Max retries: 3
    - Base delay: 1 second
    - Exponential backoff: delay * (2 ** attempt)
    - Handles rate limits and transient errors
    """
    if not self.client or not self.model_name:
        raise ValueError("Gemini client not configured")
    
    contents = [
        types.Content(
            role="user",
            parts=[types.Part(text=prompt_text)]
        )
    ]
    
    # Configure based on role complexity
    if self.role_type.lower() in self.COMPLEX_ROLES:
        config = types.GenerateContentConfig(
            temperature=1,
            top_p=0.95,
            max_output_tokens=8192,
            safety_settings=[
                types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="OFF")
            ]
        )
    else:
        config = types.GenerateContentConfig(
            temperature=1,
            top_p=1,
            max_output_tokens=4096,
            safety_settings=[
                types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="OFF")
            ]
        )
    
    response = self.client.models.generate_content(
        model=self.model_name,
        contents=contents,
        config=config
    )
    
    return response.text
```

**Personality Mapping**:
```python
def _get_tone(self):
    """Get tone based on role type"""
    tone_map = {
        "judge": "authoritative",
        "prosecutor": "assertive",
        "defense": "defensive",
        "accused": "defensive",
        "investigator": "neutral"
    }
    return tone_map.get(self.role_type, "neutral")

def _get_emotion(self):
    """Get emotion based on role type"""
    emotion_map = {
        "judge": "solemn",
        "prosecutor": "confident",
        "defense": "concerned",
        "accused": "anxious",
        "investigator": "calm"
    }
    return emotion_map.get(self.role_type, "calm")
```



---

### 3. Dynamic Agent

**Purpose**: Flexible AI agents that assume different roles based on case needs (Witnesses, Experts, Victims)

**File**: `backend/agent-orchestrator/services/dynamic_agent.py`

**Model**: Always uses Gemini 2.5 Flash for fast, cost-effective responses

**Key Attributes**:
```python
class DynamicAgent:
    agent_id: str                     # Unique agent identifier
    current_role: str                 # Currently assumed role
    current_context: str              # Role-specific context
    behavior: dict                    # Role-specific behavior traits
    memory: list                      # Conversation memory
    client: genai.Client              # Gemini API client
    model_name: str                   # gemini-2.5-flash
```

**Role Assignment**:
```python
def assume_role(self, role_type: str, context: str, behavior: dict):
    """
    Dynamically assume a specific role for this case
    
    Supported Roles:
    - eyewitness: Direct observation testimony
    - expert_forensic: Technical forensic analysis
    - expert_medical: Medical expert testimony
    - victim: Personal impact testimony
    - victim_family: Family member testimony
    """
    self.current_role = role_type
    self.current_context = context
    self.behavior = behavior
    self.memory = []
    
    # Always use Flash for dynamic agents
    self.model_name = 'gemini-2.5-flash'
    logger.info(f"Dynamic agent assuming {role_type} using model: {self.model_name}")
```

**Response Generation**:
```python
async def generate_response(self, session_id: str, stage: str, history: list, case_context: dict = None, legal_refs: list = None):
    """
    Generate role-specific response
    
    Requirements: 7.8
    """
    if not self.current_role:
        raise ValueError("Agent must be assigned a role")
    
    # Build context-aware prompt based on role type
    recent_history = history[-5:] if history else []
    history_text = "\n".join([
        f"{h.get('agentName', 'Agent')}: {h.get('content', '')}"
        for h in recent_history
    ])
    
    # Extract case details
    charges = case_context.get('charges', []) if case_context else []
    evidence = case_context.get('evidence', []) if case_context else []
    entities = case_context.get('entities', {}) if case_context else {}
    
    # Build role-specific prompts
    if 'witness' in self.current_role.lower():
        prompt_text = self._build_witness_prompt(stage, history_text, charges, evidence, entities)
    elif 'medical' in self.current_role.lower() or 'expert' in self.current_role.lower():
        prompt_text = self._build_expert_prompt(stage, history_text, charges, evidence)
    elif 'victim' in self.current_role.lower():
        prompt_text = self._build_victim_prompt(stage, history_text, charges, evidence)
    else:
        prompt_text = self._build_generic_prompt(stage, history_text, charges)
    
    try:
        contents = [types.Content(role="user", parts=[types.Part(text=prompt_text)])]
        
        config = types.GenerateContentConfig(
            temperature=1,
            top_p=1,
            max_output_tokens=4096,
            safety_settings=[
                types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="OFF")
            ]
        )
        
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=contents,
            config=config
        )
        
        self.memory.append({"stage": stage, "response": response.text})
        return {"content": response.text, "tone": "neutral", "emotion": "calm"}
    except Exception as e:
        logger.error(f"Error generating dynamic agent response: {e}", exc_info=True)
        return {"content": f"[{self.current_role} speaking]", "tone": "neutral", "emotion": "calm"}
```

**Role-Specific Prompt Builders**:

```python
def _build_witness_prompt(self, stage: str, history: str, charges: list, evidence: list, entities: dict):
    """Build interactive witness testimony prompt"""
    witness_name = self.behavior.get('name', 'Witness')
    
    if stage == 'examination':
        return f"""You are {witness_name}, an eyewitness testifying in a criminal trial.

CASE DETAILS:
- Charges: {', '.join(charges)}
- Your role: {self.current_context}

WHAT YOU SAW:
Based on the evidence, you witnessed the incident firsthand. Provide specific, detailed testimony about:
- What you observed at the scene
- The sequence of events
- The defendant's actions and behavior
- Any relevant details that support the prosecution's case

RECENT COURTROOM EXCHANGE:
{history}

INSTRUCTIONS:
- Speak in first person ("I saw...", "I witnessed...")
- Be specific with details (time, location, actions)
- Show emotion appropriate to what you witnessed (concern, shock, clarity)
- Answer the prosecutor's questions directly
- Provide 3-5 sentences of detailed testimony

Your testimony:"""
    
    elif stage == 'cross':
        return f"""You are {witness_name}, being cross-examined by the defense attorney.

CASE DETAILS:
- Charges: {', '.join(charges)}
- Your previous testimony: {self.memory[-1]['response'] if self.memory else 'You testified about witnessing the incident'}

RECENT COURTROOM EXCHANGE:
{history}

INSTRUCTIONS:
The defense is trying to challenge your testimony. You should:
- Remain calm and consistent with your earlier testimony
- Acknowledge any uncertainties honestly ("I'm not sure about that detail")
- Defend your observations when you're certain
- Don't be defensive, but be firm about what you saw
- Show slight nervousness but maintain credibility
- Provide 2-4 sentences responding to the defense's questions

Your response:"""
    
    else:
        return f"""You are {witness_name}, a witness in this trial.

Context: {self.current_context}
Stage: {stage}
Recent exchange: {history}

Provide a brief, relevant statement (2-3 sentences) appropriate for the {stage} stage."""

def _build_expert_prompt(self, stage: str, history: str, charges: list, evidence: list):
    """Build expert witness prompt with technical analysis"""
    expert_type = self.behavior.get('expertise', 'forensic analysis')
    
    if stage == 'examination':
        return f"""You are a medical/forensic expert providing professional testimony.

CASE DETAILS:
- Charges: {', '.join(charges)}
- Your expertise: {expert_type}
- Evidence to analyze: {', '.join(evidence[:3]) if evidence else 'Physical evidence from the scene'}

RECENT COURTROOM EXCHANGE:
{history}

INSTRUCTIONS:
Provide expert analysis that:
- Uses professional medical/forensic terminology
- Explains technical findings in clear terms for the jury
- Links physical evidence to the charges
- Supports conclusions with scientific reasoning
- Maintains objectivity and professional demeanor
- Provides 3-5 sentences of expert testimony

Your expert testimony:"""
    
    elif stage == 'cross':
        return f"""You are a medical/forensic expert being cross-examined.

Your previous testimony: {self.memory[-1]['response'] if self.memory else 'You provided expert analysis'}

RECENT COURTROOM EXCHANGE:
{history}

INSTRUCTIONS:
- Defend your methodology and conclusions professionally
- Acknowledge limitations of the evidence when appropriate
- Use technical language but remain accessible
- Don't be defensive, maintain expert authority
- Provide 2-4 sentences

Your response:"""
    
    else:
        return f"""You are an expert witness with expertise in {expert_type}.

Stage: {stage}
Recent exchange: {history}

Provide a brief professional statement (2-3 sentences)."""

def _build_victim_prompt(self, stage: str, history: str, charges: list, evidence: list):
    """Build victim testimony prompt with emotional impact"""
    if stage == 'examination':
        return f"""You are the victim in this case, providing your personal testimony.

CASE DETAILS:
- Charges: {', '.join(charges)}
- What happened to you: {self.current_context}

RECENT COURTROOM EXCHANGE:
{history}

INSTRUCTIONS:
Share your experience with:
- Personal account of what happened
- The impact on your life
- Emotional but composed delivery
- Specific details about the incident
- How it has affected you physically/emotionally
- Provide 3-5 sentences of heartfelt testimony

Your testimony:"""
    
    elif stage == 'cross':
        return f"""You are the victim being cross-examined by the defense.

RECENT COURTROOM EXCHANGE:
{history}

INSTRUCTIONS:
- Remain composed despite difficult questions
- Stand by your account of events
- Show appropriate emotion (pain, frustration, resolve)
- Don't be hostile, but be firm
- Provide 2-4 sentences

Your response:"""
    
    else:
        return f"""You are the victim in this case.

Context: {self.current_context}
Stage: {stage}
Recent exchange: {history}

Provide a brief statement (2-3 sentences) about your experience."""
```

**Memory Management**:
```python
def reset(self):
    """Reset agent state for reuse"""
    self.current_role = None
    self.current_context = None
    self.behavior = None
    self.memory = []
```

---

### 4. WebSocket Manager

**Purpose**: Real-time message broadcasting to connected frontend clients

**File**: `backend/agent-orchestrator/services/websocket_manager.py`

**Key Attributes**:
```python
class WebSocketManager:
    connections: Dict[str, List[WebSocket]]  # Session ID -> List of WebSocket connections
```

**Connection Management**:
```python
async def connect(self, session_id: str, websocket: WebSocket):
    """
    Accept new WebSocket connection for session
    
    Requirements: 7.3
    """
    await websocket.accept()
    
    if session_id not in self.connections:
        self.connections[session_id] = []
    
    self.connections[session_id].append(websocket)
    logger.info(f"WebSocket connected for session {session_id}. Total connections: {len(self.connections[session_id])}")

def disconnect(self, session_id: str, websocket: WebSocket):
    """
    Remove WebSocket connection
    
    Requirements: 7.3
    """
    if session_id in self.connections:
        self.connections[session_id].remove(websocket)
        
        # Clean up empty session lists
        if not self.connections[session_id]:
            del self.connections[session_id]
    
    logger.info(f"WebSocket disconnected for session {session_id}")
```

**Message Broadcasting**:
```python
async def broadcast(self, session_id: str, message: dict):
    """
    Broadcast message to all connected clients for session
    
    Message Types:
    - agent_message: Agent speech
    - status_update: Stage changes
    - error: Error notifications
    
    Requirements: 7.3
    """
    if session_id not in self.connections:
        logger.warning(f"No connections for session {session_id}")
        return
    
    # Send to all connected clients
    disconnected = []
    for websocket in self.connections[session_id]:
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error broadcasting to websocket: {e}")
            disconnected.append(websocket)
    
    # Clean up disconnected clients
    for websocket in disconnected:
        self.disconnect(session_id, websocket)
```

**Message Format**:
```json
{
  "type": "agent_message",
  "message": {
    "id": "msg-uuid",
    "sessionId": "session-uuid",
    "agentId": "agent-uuid",
    "agentRole": "prosecutor",
    "agentName": "Sarah Chen",
    "content": "Your Honor, the evidence clearly shows...",
    "tone": "assertive",
    "emotion": "confident",
    "stage": "opening",
    "timestamp": "2024-01-15T10:30:00Z"
  }
}
```

---

### 5. Legal Reference Engine

**Purpose**: Retrieve relevant laws and precedents from BigQuery legal database

**File**: `backend/agent-orchestrator/services/legal_reference_engine.py`

**Database Tables**:
- `legal_db.ipc_sections`: Indian Penal Code sections
- `legal_db.us_federal_code`: US Federal Law sections
- `legal_db.precedents`: Case precedents

**Key Methods**:

```python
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
```

**IPC Query**:
```python
async def _query_ipc(self, charges: List[str]) -> List[Dict]:
    """Query Indian Penal Code sections"""
    # Build search terms
    search_terms = ' OR '.join([
        f"LOWER(description) LIKE '%{charge.lower()}%'"
        for charge in charges[:3]
    ])
    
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
```

**US Code Query**:
```python
async def _query_us_code(self, charges: List[str]) -> List[Dict]:
    """Query US Federal Code sections"""
    search_terms = ' OR '.join([
        f"LOWER(description) LIKE '%{charge.lower()}%'"
        for charge in charges[:3]
    ])
    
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
```

**Example Output**:
```python
[
    {
        'jurisdiction': 'india',
        'section': 'IPC 302',
        'title': 'Punishment for murder',
        'description': 'Whoever commits murder shall be punished with death or imprisonment for life, and shall also be liable to fine.',
        'penalty': 'Death or life imprisonment'
    },
    {
        'jurisdiction': 'india',
        'section': 'IPC 304',
        'title': 'Culpable homicide not amounting to murder',
        'description': 'Whoever commits culpable homicide not amounting to murder shall be punished...',
        'penalty': 'Imprisonment up to 10 years'
    }
]
```

---

### 6. Retry Handler

**Purpose**: Exponential backoff retry logic for Gemini API calls

**File**: `backend/agent-orchestrator/services/retry_handler.py`

**Decorator Implementation**:
```python
def with_retry(max_retries=3, base_delay=1.0):
    """
    Decorator for retry logic with exponential backoff
    
    Parameters:
    - max_retries: Maximum number of retry attempts (default: 3)
    - base_delay: Base delay in seconds (default: 1.0)
    
    Backoff Strategy:
    - Attempt 1: base_delay * (2 ** 0) = 1 second
    - Attempt 2: base_delay * (2 ** 1) = 2 seconds
    - Attempt 3: base_delay * (2 ** 2) = 4 seconds
    
    Handles:
    - Rate limit errors (429)
    - Transient network errors
    - API timeouts
    """
    def decorator(func):
        async def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise
                    
                    delay = base_delay * (2 ** attempt)
                    logger.warning(f"Retry attempt {attempt + 1}/{max_retries} after {delay}s delay. Error: {e}")
                    await asyncio.sleep(delay)
            
            raise Exception(f"Failed after {max_retries} retries")
        
        return wrapper
    return decorator
```

**Usage Example**:
```python
@with_retry(max_retries=3, base_delay=1.0)
async def _call_gemini(self, prompt_text: str) -> str:
    response = self.client.models.generate_content(
        model=self.model_name,
        contents=contents,
        config=config
    )
    return response.text
```



---

## 5-Stage Debate System

### Stage Overview

```mermaid
graph LR
    S1[Stage 1<br/>Opening<br/>2 turns] --> S2[Stage 2<br/>Examination<br/>2-10 turns]
    S2 --> S3[Stage 3<br/>Cross-Exam<br/>2-10 turns]
    S3 --> S4[Stage 4<br/>Closing<br/>2-10 turns]
    S4 --> S5[Stage 5<br/>Verdict<br/>1 turn]
    S5 --> OUT[Auto-Trigger<br/>Video + Report]
    
    style S1 fill:#E8F5E9
    style S2 fill:#FFF3E0
    style S3 fill:#FCE4EC
    style S4 fill:#E3F2FD
    style S5 fill:#F3E5F5
    style OUT fill:#FFD700
```

### Stage Details

| Stage | Turns | Participants | Purpose | Duration |
|-------|-------|--------------|---------|----------|
| **1. Opening** | 2 | Prosecutor → Defense | Present case overview | 20-40s |
| **2. Examination** | 2-10 | Prosecutor + Witnesses/Experts | Build prosecution case | 60-180s |
| **3. Cross-Examination** | 2-10 | Defense + Witnesses/Experts | Challenge prosecution | 60-180s |
| **4. Closing** | 2 | Prosecutor → Defense | Final arguments | 20-40s |
| **5. Verdict** | 1 | Judge only | Final judgment | 30-60s |

### Stage 1: Opening Statements

**Purpose**: Establish case narrative and key arguments

**Turn Order**: Prosecutor → Defense

**Agent Behavior**:
- **Prosecutor**: Present charges, outline evidence, establish guilt narrative
- **Defense**: Challenge prosecution theory, establish reasonable doubt, preview defense strategy

**Example Prompt** (Prosecutor):
```
You are Sarah Chen, a prosecutor in a courtroom trial.

Your Personality: ['assertive', 'detail-oriented', 'persuasive']
Speaking Style: confident and direct

Case Details:
- Charges: Murder, Assault
- Stage: OPENING

Legal References Available:
- IPC 302: Punishment for murder
- IPC 304: Culpable homicide not amounting to murder

Recent Courtroom Exchange:
Trial is beginning

As Sarah Chen, provide your opening statement. Be professional, stay in character, and reference legal codes when appropriate. Respond in 2-4 sentences.
```



### Stage 2: Examination

**Purpose**: Prosecutor questions witnesses and experts to build case

**Turn Order**: Prosecutor → Witness → Prosecutor → Expert → ... (Interactive Q&A)

**Max Turns**: 10 (5 Q&A pairs)

**Agent Behavior**:
- **Prosecutor**: Ask direct questions to elicit testimony supporting charges
- **Witnesses**: Provide eyewitness accounts with specific details
- **Experts**: Offer technical/forensic analysis with professional terminology

**Interactive Flow**:
1. Prosecutor asks question
2. Witness/Expert responds
3. Repeat for each witness/expert
4. Natural conclusion or max turns reached

### Stage 3: Cross-Examination

**Purpose**: Defense challenges prosecution witnesses

**Turn Order**: Defense → Witness → Defense → Expert → ... (Interactive Q&A)

**Max Turns**: 10 (5 Q&A pairs)

**Agent Behavior**:
- **Defense**: Challenge credibility, expose inconsistencies, establish reasonable doubt
- **Witnesses**: Defend testimony while acknowledging uncertainties
- **Experts**: Maintain professional authority while acknowledging limitations

### Stage 4: Closing Arguments

**Purpose**: Final persuasive arguments before verdict

**Turn Order**: Prosecutor → Defense

**Agent Behavior**:
- **Prosecutor**: Summarize evidence, reinforce guilt narrative, request conviction
- **Defense**: Highlight reasonable doubt, challenge evidence, request acquittal

### Stage 5: Verdict

**Purpose**: Judge delivers final judgment with legal reasoning

**Turn Order**: Judge only (1 turn)

**Agent Behavior**:
- **Judge**: Comprehensive verdict considering all evidence, arguments, and legal references
- Includes legal citations
- Authoritative and solemn tone
- Clear guilty/not guilty determination

**Verdict Context**:
```python
verdict_context = {
    'charges': ['Murder', 'Assault'],
    'evidence': ['Forensic report', 'Eyewitness testimony', 'Medical records'],
    'prosecutor_arguments': [
        "The forensic evidence clearly links the defendant to the crime scene",
        "Multiple eyewitnesses place the defendant at the location",
        "The defendant had clear motive and opportunity"
    ],
    'defense_arguments': [
        "The forensic evidence is circumstantial and inconclusive",
        "Eyewitness testimony is unreliable due to poor lighting conditions",
        "No direct evidence connects the defendant to the actual crime"
    ],
    'legal_references': [
        {'section': 'IPC 302', 'title': 'Punishment for murder'},
        {'section': 'IPC 304', 'title': 'Culpable homicide not amounting to murder'}
    ]
}
```



---

## Agent Management

### Fixed vs Dynamic Agents

| Aspect | Fixed Agents | Dynamic Agents |
|--------|--------------|----------------|
| **Roles** | Judge, Prosecutor, Defense, Accused, Investigator | Witnesses, Experts, Victims |
| **Persistence** | Permanent for session | Allocated per case, released after |
| **Model** | Gemini 2.5 Pro (complex) / Flash (simple) | Gemini 2.5 Flash only |
| **Personality** | Predefined, consistent | Assumed based on role |
| **Complexity** | High (legal reasoning) | Medium (testimonial) |
| **Cost** | Higher (Pro model) | Lower (Flash model) |

### Agent Pool Management

**Fixed Agent Allocation**:
1. Created during role assignment phase
2. Stored in `roles` collection
3. Loaded at debate start
4. Persist throughout session
5. Not released (permanent)

**Dynamic Agent Allocation**:
1. Allocated from pool during role assignment
2. Stored in `dynamic_agent_allocations` collection
3. Assume specific role with context
4. Loaded at debate start
5. Released back to pool after verdict

**Release Process**:
```python
async def _release_dynamic_agents(self, session_id: str):
    """
    POST /release-agents/{sessionId} to Role Assignment Service
    
    Actions:
    1. Mark agents as available in pool
    2. Clear role assignments
    3. Reset agent state
    4. Make available for next case
    """
    await httpx.post(
        f"{role_assignment_url}/release-agents/{session_id}",
        timeout=30.0
    )
```

### Model Selection Strategy

**Gemini 2.5 Pro** (Complex Roles):
- Judge: Requires deep legal reasoning, precedent analysis
- Prosecutor: Strategic case building, evidence synthesis
- Defense: Complex defense strategies, legal argumentation
- Configuration: temperature=1, top_p=0.95, max_tokens=8192

**Gemini 2.5 Flash** (Simple Roles):
- Witnesses: Straightforward testimony
- Experts: Technical but focused responses
- Victims: Personal accounts
- Accused: Simple defensive statements
- Configuration: temperature=1, top_p=1, max_tokens=4096

**Cost-Performance Trade-off**:
- Pro: $7/1M input tokens, $21/1M output tokens
- Flash: $0.075/1M input tokens, $0.30/1M output tokens
- ~100x cost difference
- Pro used only where advanced reasoning required



---

## WebSocket Communication

### Connection Flow

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant WS as WebSocket Endpoint
    participant WSM as WebSocket Manager
    participant DM as Debate Manager
    
    FE->>WS: Connect to /courtroom/{sessionId}
    WS->>WSM: connect(sessionId, websocket)
    WSM->>WSM: Add to connections[sessionId]
    WSM->>FE: Connection accepted
    
    loop Debate in progress
        DM->>WSM: broadcast(sessionId, message)
        WSM->>FE: send_json(message)
    end
    
    FE->>WS: Disconnect
    WS->>WSM: disconnect(sessionId, websocket)
    WSM->>WSM: Remove from connections[sessionId]
```

### Message Types

**1. Agent Message**:
```json
{
  "type": "agent_message",
  "message": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "sessionId": "session-123",
    "agentId": "agent-456",
    "agentRole": "prosecutor",
    "agentName": "Sarah Chen",
    "content": "Your Honor, the evidence clearly demonstrates...",
    "tone": "assertive",
    "emotion": "confident",
    "stage": "opening",
    "timestamp": "2024-01-15T10:30:00.000Z"
  }
}
```

**2. Status Update**:
```json
{
  "type": "status_update",
  "status": "STAGE_EXAMINATION"
}
```

**3. Error Message**:
```json
{
  "type": "error",
  "error": "Failed to generate agent response"
}
```

### Frontend Integration

**Connection Setup**:
```typescript
const ws = new WebSocket(
  `wss://agent-orchestrator-201655262895.us-central1.run.app/courtroom/${sessionId}`
);

ws.onopen = () => {
  console.log('Connected to courtroom');
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  
  if (data.type === 'agent_message') {
    displayMessage(data.message);
  } else if (data.type === 'status_update') {
    updateStage(data.status);
  } else if (data.type === 'error') {
    showError(data.error);
  }
};

ws.onerror = (error) => {
  console.error('WebSocket error:', error);
};

ws.onclose = () => {
  console.log('Disconnected from courtroom');
};
```

### Connection Management

**Multiple Clients**:
- Multiple frontend clients can connect to same session
- All clients receive same messages
- Useful for observers/spectators

**Disconnection Handling**:
- Automatic cleanup on disconnect
- No impact on debate flow
- Clients can reconnect anytime

**Error Recovery**:
- Failed sends logged but don't stop debate
- Disconnected clients removed from list
- Debate continues even if all clients disconnect



---

## Legal Reference Integration

### BigQuery Integration

**Database**: `legal_db` dataset in BigQuery

**Tables**:
1. `ipc_sections`: Indian Penal Code
2. `us_federal_code`: US Federal Law
3. `precedents`: Case precedents

### Query Strategy

**Charge-Based Retrieval**:
```sql
SELECT section_number, title, description, penalty
FROM `legal_db.ipc_sections`
WHERE is_active = TRUE
AND (
  LOWER(description) LIKE '%murder%' OR
  LOWER(description) LIKE '%assault%'
)
LIMIT 5
```

**Jurisdiction Handling**:
- India: Query `ipc_sections`
- US: Query `us_federal_code`
- Automatic selection based on case jurisdiction

### Integration with Agents

**Prompt Enhancement**:
```python
legal_context = """
Legal References Available:
- IPC 302: Punishment for murder
- IPC 304: Culpable homicide not amounting to murder
- IPC 323: Punishment for voluntarily causing hurt
"""

prompt = f"""
{agent_context}
{legal_context}
{case_details}

Provide your statement referencing relevant legal codes.
"""
```

**Verdict Citations**:
```python
citations = [
    {
        'jurisdiction': 'india',
        'section': 'IPC 302',
        'description': 'Punishment for murder'
    },
    {
        'jurisdiction': 'india',
        'section': 'IPC 304',
        'description': 'Culpable homicide not amounting to murder'
    }
]

verdict_message = {
    'content': judge_verdict,
    'legalCitations': citations
}
```

### Performance Optimization

**Caching Strategy**:
- Query once at debate start
- Reuse for all stages
- No repeated BigQuery calls

**Query Limits**:
- Max 5 sections per query
- Most relevant sections first
- Prevents prompt overflow



---

## Auto-Trigger System

### Output Generation Flow

```mermaid
sequenceDiagram
    participant DM as Debate Manager
    participant FS as Firestore
    participant VG as Video Generator
    participant RG as Report Generator
    
    Note over DM: Verdict complete
    
    DM->>FS: Initialize outputs document<br/>videoStatus: generating<br/>pdfStatus: generating
    
    par Concurrent Triggers
        DM->>VG: POST /generate-video<br/>{sessionId}
        Note over VG: Async video generation<br/>8-second verdict video
    and
        DM->>RG: POST /generate-report<br/>{sessionId}
        Note over RG: Async PDF generation<br/>Complete case report
    end
    
    Note over DM: Fire and forget<br/>Don't wait for completion
    
    VG->>FS: Update videoStatus: complete<br/>videoUrl: gs://...
    RG->>FS: Update pdfStatus: complete<br/>pdfUrl: gs://...
```

### Implementation

**Trigger Method**:
```python
async def _trigger_output_generation(self, session_id: str):
    """
    Trigger video and report generation via direct API calls
    
    Requirements: 7.7
    """
    try:
        import httpx
        
        video_url = os.getenv('VIDEO_GENERATOR_URL')
        report_url = os.getenv('REPORT_GENERATOR_URL')
        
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
            # Trigger both concurrently (fire and forget)
            await client.post(
                f"{video_url}/generate-video",
                json={'sessionId': session_id}
            )
            await client.post(
                f"{report_url}/generate-report",
                json={'sessionId': session_id}
            )
        
        logger.info(f"Output generation triggered for session {session_id}")
        
    except Exception as e:
        logger.error(f"Error triggering output generation: {e}")
```

### Fire-and-Forget Pattern

**Why Fire-and-Forget**:
- Video generation takes 30-60 seconds
- PDF generation takes 10-20 seconds
- Don't block debate completion
- Frontend polls for completion

**Status Tracking**:
```python
# Initial state
{
  'videoStatus': 'generating',
  'pdfStatus': 'generating',
  'videoProgress': 0,
  'pdfProgress': 0
}

# Video complete
{
  'videoStatus': 'complete',
  'videoUrl': 'gs://bucket/videos/session-123.mp4',
  'videoProgress': 100
}

# PDF complete
{
  'pdfStatus': 'complete',
  'pdfUrl': 'gs://bucket/reports/session-123.pdf',
  'pdfProgress': 100
}
```

### Error Handling

**Trigger Failures**:
- Logged but don't fail debate
- Frontend shows generation pending
- User can manually retry

**Service Unavailable**:
- Timeout after 10 seconds
- Continue with debate completion
- Outputs can be generated later



---

## API Endpoints

### POST /start-debate

Start courtroom debate for a session.

**Request**:
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Response** (200 OK):
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "status": "debate_started"
}
```

**Error Response** (500):
```json
{
  "detail": "Error message"
}
```

**Process**:
1. Load agents from Firestore
2. Load case data
3. Get legal references
4. Execute 5-stage debate
5. Trigger outputs
6. Release agents
7. Return success

**Duration**: 2-5 minutes (async, returns immediately)

### WebSocket /courtroom/{session_id}

Real-time debate streaming.

**Connection**:
```javascript
const ws = new WebSocket(
  'wss://agent-orchestrator-201655262895.us-central1.run.app/courtroom/session-123'
);
```

**Messages Received**:
- `agent_message`: Agent speech
- `status_update`: Stage changes
- `error`: Error notifications

**Connection Lifecycle**:
1. Client connects
2. Connection accepted
3. Receive real-time messages
4. Client disconnects (manual or error)
5. Connection cleaned up

### GET /health

Health check endpoint.

**Response** (200 OK):
```json
{
  "status": "healthy",
  "service": "agent-orchestrator"
}
```



---

## Data Models

### Message Model

```python
{
    'id': str,                    # UUID
    'sessionId': str,             # Session UUID
    'agentId': str,               # Agent UUID
    'agentRole': str,             # judge, prosecutor, defense, witness, etc.
    'agentName': str,             # Agent display name
    'content': str,               # Message content
    'tone': str,                  # assertive, defensive, neutral, authoritative
    'emotion': str,               # confident, anxious, calm, solemn
    'timestamp': datetime,        # UTC timestamp
    'stage': str,                 # opening, examination, cross, closing, verdict
    'legalCitations': List[dict]  # Optional, only for verdict
}
```

### Agent Model (Fixed)

```python
{
    'agentId': str,               # UUID
    'name': str,                  # Display name
    'roleType': str,              # judge, prosecutor, defense, accused, investigator
    'personality': {
        'traits': List[str],      # ['assertive', 'detail-oriented']
        'speaking_style': str     # 'confident and direct'
    },
    'sessionId': str              # Associated session
}
```

### Agent Model (Dynamic)

```python
{
    'agentId': str,               # UUID
    'roleType': str,              # witness, expert_forensic, victim, etc.
    'context': str,               # Role-specific context
    'behavior': {
        'name': str,              # Witness name
        'expertise': str,         # For experts
        'traits': List[str]       # Role-specific traits
    },
    'sessionId': str,             # Associated session
    'status': str                 # allocated, released
}
```

### Verdict Context Model

```python
{
    'charges': List[str],         # ['Murder', 'Assault']
    'evidence': List[str],        # ['Forensic report', 'Eyewitness testimony']
    'prosecutor_arguments': List[str],  # Last 3 prosecutor messages
    'defense_arguments': List[str],     # Last 3 defense messages
    'legal_references': List[dict]      # Relevant legal sections
}
```

### Legal Reference Model

```python
{
    'jurisdiction': str,          # 'india' or 'us'
    'section': str,               # 'IPC 302' or '18 USC 1111'
    'title': str,                 # 'Punishment for murder'
    'description': str,           # Full legal text
    'penalty': str                # 'Death or life imprisonment'
}
```



---

## Error Handling

### Agent Response Failures

**Retry Logic**:
```python
@with_retry(max_retries=3, base_delay=1.0)
async def _call_gemini(self, prompt_text: str) -> str:
    # Exponential backoff: 1s, 2s, 4s
    response = self.client.models.generate_content(...)
    return response.text
```

**Fallback Response**:
```python
try:
    content = await self._call_gemini(prompt)
except Exception as e:
    logger.error(f"Error after retries: {e}")
    # Return fallback
    content = f"[{self.name}] I am ready to proceed with the {stage} phase."
```

### WebSocket Errors

**Connection Failures**:
- Logged but don't stop debate
- Debate continues without broadcasting
- Clients can reconnect

**Send Failures**:
- Individual send failures logged
- Failed connections removed
- Other connections continue receiving

### Database Errors

**Firestore Failures**:
```python
try:
    self.db.collection('messages').add(msg)
except Exception as e:
    logger.error(f"Failed to store message: {e}")
    # Continue debate, message lost
```

**BigQuery Failures**:
```python
try:
    legal_refs = await self.legal_engine.get_relevant_laws(charges)
except Exception as e:
    logger.error(f"Failed to get legal refs: {e}")
    legal_refs = []  # Continue without legal references
```

### Service Communication Errors

**Output Trigger Failures**:
```python
try:
    await client.post(f"{video_url}/generate-video", ...)
except Exception as e:
    logger.error(f"Failed to trigger video: {e}")
    # Continue, outputs can be generated later
```

**Agent Release Failures**:
```python
try:
    await client.post(f"{role_assignment_url}/release-agents/{session_id}")
except Exception as e:
    logger.error(f"Failed to release agents: {e}")
    # Don't fail debate, agents will timeout eventually
```

### Error Recovery Strategy

**Graceful Degradation**:
1. Retry with exponential backoff
2. Use fallback responses
3. Continue debate flow
4. Log errors for monitoring
5. Don't fail entire debate for single error

**Critical vs Non-Critical**:
- **Critical**: Agent loading, case data loading (fail debate)
- **Non-Critical**: Individual messages, WebSocket sends, output triggers (log and continue)



---

## Performance Metrics

### Timing Breakdown

| Metric | Value | Notes |
|--------|-------|-------|
| **Total Debate Duration** | 2-5 minutes | All 5 stages |
| **Stage 1 (Opening)** | 20-40 seconds | 2 turns |
| **Stage 2 (Examination)** | 60-180 seconds | 2-10 turns |
| **Stage 3 (Cross)** | 60-180 seconds | 2-10 turns |
| **Stage 4 (Closing)** | 20-40 seconds | 2 turns |
| **Stage 5 (Verdict)** | 30-60 seconds | 1 turn |
| **Agent Response Time (Pro)** | 8-12 seconds | Gemini 2.5 Pro |
| **Agent Response Time (Flash)** | 3-5 seconds | Gemini 2.5 Flash |
| **WebSocket Latency** | <100ms | Real-time streaming |
| **Message Storage** | <1 second | Firestore write |
| **Legal Reference Query** | 1-2 seconds | BigQuery (once per debate) |
| **Output Trigger** | <500ms | HTTP POST (fire-and-forget) |

### Resource Usage

**Memory**:
- Base: ~200 MB
- Per debate: +50 MB
- Peak: ~500 MB (multiple concurrent debates)

**CPU**:
- Idle: <5%
- Active debate: 10-20%
- Peak: 40% (multiple debates)

**Network**:
- Gemini API calls: ~10 KB/request, ~50 KB/response
- WebSocket: ~1 KB/message
- Firestore: ~2 KB/write
- BigQuery: ~5 KB/query

### Scalability

**Concurrent Debates**:
- Tested: 10 concurrent debates
- Recommended: 5 concurrent debates per instance
- Bottleneck: Gemini API rate limits

**Cloud Run Configuration**:
- Min instances: 0
- Max instances: 5
- Memory: 2 GB
- CPU: 2
- Timeout: 600 seconds (10 minutes)

### Cost Analysis

**Per Debate Cost** (Estimated):
- Gemini 2.5 Pro: ~$0.10 (Judge, Prosecutor, Defense)
- Gemini 2.5 Flash: ~$0.01 (Witnesses, Experts)
- BigQuery: ~$0.001 (1 query)
- Firestore: ~$0.01 (20-30 writes)
- Cloud Run: ~$0.02 (5 minutes)
- **Total**: ~$0.14 per debate



---

## Configuration

### Environment Variables

```bash
# Required
GEMINI_API_KEY=your-gemini-api-key
GCP_PROJECT_ID=santanu-hackathon
BIGQUERY_DATASET=legal_db

# Service URLs
VIDEO_GENERATOR_URL=https://video-generator-etgrm7uwsa-uc.a.run.app
REPORT_GENERATOR_URL=https://report-generator-etgrm7uwsa-uc.a.run.app
ROLE_ASSIGNMENT_URL=https://role-assignment-etgrm7uwsa-uc.a.run.app

# Optional
PORT=8003
MAX_TURNS_PER_STAGE=10
TURN_TIMEOUT=120
ENABLE_CLOUD_LOGGING=true
```

### Gemini Configuration

**Gemini 2.5 Pro** (Complex Roles):
```python
config = types.GenerateContentConfig(
    temperature=1,
    top_p=0.95,
    max_output_tokens=8192,
    safety_settings=[
        types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="OFF"),
        types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="OFF"),
        types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="OFF"),
        types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="OFF")
    ]
)
```

**Gemini 2.5 Flash** (Simple Roles):
```python
config = types.GenerateContentConfig(
    temperature=1,
    top_p=1,
    max_output_tokens=4096,
    safety_settings=[
        types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="OFF"),
        types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="OFF"),
        types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="OFF"),
        types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="OFF")
    ]
)
```

### Firestore Collections

**roles**:
```javascript
{
  agentId: string,
  name: string,
  roleType: string,
  personality: object,
  sessionId: string
}
```

**dynamic_agent_allocations**:
```javascript
{
  agentId: string,
  roleType: string,
  context: string,
  behavior: object,
  sessionId: string,
  status: string
}
```

**messages**:
```javascript
{
  id: string,
  sessionId: string,
  agentId: string,
  agentRole: string,
  agentName: string,
  content: string,
  tone: string,
  emotion: string,
  timestamp: timestamp,
  stage: string,
  legalCitations: array  // Optional
}
```

**sessions**:
```javascript
{
  sessionId: string,
  status: string,  // DEBATE_IN_PROGRESS, VERDICT_ANNOUNCED, ERROR
  updatedAt: timestamp
}
```

**outputs**:
```javascript
{
  sessionId: string,
  videoStatus: string,
  pdfStatus: string,
  videoProgress: number,
  pdfProgress: number,
  videoUrl: string,
  pdfUrl: string
}
```



---

## Testing

### Unit Tests

**Test Agent Response Generation**:
```python
async def test_fixed_agent_response():
    agent = FixedAgent('agent-001', 'Judge Anderson', 'judge', {
        'traits': ['impartial', 'authoritative'],
        'speaking_style': 'formal and measured'
    })
    
    response = await agent.generate_response(
        session_id='test',
        stage='verdict',
        history=[],
        case_context={'charges': ['Murder']},
        legal_refs=[{'section': 'IPC 302', 'title': 'Punishment for murder'}]
    )
    
    assert 'content' in response
    assert 'tone' in response
    assert 'emotion' in response
    assert response['tone'] == 'authoritative'
```

**Test Stage Execution**:
```python
async def test_opening_stage():
    debate_manager = DebateManager()
    ws_manager = WebSocketManager()
    
    agents = {
        'prosecutor': FixedAgent('p1', 'Prosecutor', 'prosecutor', {}),
        'defense': FixedAgent('d1', 'Defense', 'defense', {})
    }
    
    await debate_manager._run_stage(
        'test-session',
        'opening',
        agents,
        {'charges': ['Assault']},
        [],
        ws_manager
    )
    
    # Verify 2 messages generated
    messages = db.collection('messages').where('sessionId', '==', 'test-session').get()
    assert len(list(messages)) == 2
```

**Test Retry Logic**:
```python
async def test_retry_with_failure():
    call_count = 0
    
    @with_retry(max_retries=3, base_delay=0.1)
    async def failing_function():
        nonlocal call_count
        call_count += 1
        if call_count < 3:
            raise Exception("Temporary failure")
        return "Success"
    
    result = await failing_function()
    assert result == "Success"
    assert call_count == 3
```

### Integration Tests

**Test Complete Debate Flow**:
```python
async def test_complete_debate():
    # Setup
    session_id = 'test-session-123'
    ws_manager = WebSocketManager()
    debate_manager = DebateManager()
    
    # Create test data
    create_test_agents(session_id)
    create_test_case_data(session_id)
    
    # Run debate
    await debate_manager.start_debate(session_id, ws_manager)
    
    # Verify
    session = db.collection('sessions').document(session_id).get()
    assert session.to_dict()['status'] == 'VERDICT_ANNOUNCED'
    
    messages = db.collection('messages').where('sessionId', '==', session_id).get()
    assert len(list(messages)) >= 5  # At least one message per stage
```

**Test WebSocket Broadcasting**:
```python
async def test_websocket_broadcast():
    ws_manager = WebSocketManager()
    session_id = 'test-session'
    
    # Mock websocket
    mock_ws = MockWebSocket()
    await ws_manager.connect(session_id, mock_ws)
    
    # Broadcast message
    test_message = {'type': 'agent_message', 'content': 'Test'}
    await ws_manager.broadcast(session_id, test_message)
    
    # Verify
    assert mock_ws.sent_messages[0] == test_message
```

### Load Testing

**Concurrent Debates**:
```python
async def test_concurrent_debates():
    tasks = []
    for i in range(5):
        session_id = f'test-session-{i}'
        task = debate_manager.start_debate(session_id, ws_manager)
        tasks.append(task)
    
    # Run all concurrently
    await asyncio.gather(*tasks)
    
    # Verify all completed
    for i in range(5):
        session = db.collection('sessions').document(f'test-session-{i}').get()
        assert session.to_dict()['status'] == 'VERDICT_ANNOUNCED'
```



---

## Deployment

### Docker Build

**Dockerfile**:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8003}
```

**Build Command**:
```bash
cd backend/agent-orchestrator
docker build -t agent-orchestrator:latest .
```

### Cloud Run Deployment

**Deploy Script**:
```bash
#!/bin/bash

gcloud run deploy agent-orchestrator \
  --source backend/agent-orchestrator \
  --region us-central1 \
  --set-env-vars GEMINI_API_KEY=$GEMINI_API_KEY \
  --set-env-vars GCP_PROJECT_ID=santanu-hackathon \
  --set-env-vars BIGQUERY_DATASET=legal_db \
  --set-env-vars VIDEO_GENERATOR_URL=$VIDEO_GENERATOR_URL \
  --set-env-vars REPORT_GENERATOR_URL=$REPORT_GENERATOR_URL \
  --set-env-vars ROLE_ASSIGNMENT_URL=$ROLE_ASSIGNMENT_URL \
  --set-env-vars ENABLE_CLOUD_LOGGING=true \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2 \
  --timeout 600 \
  --max-instances 5 \
  --min-instances 0
```

**Manual Deployment**:
```bash
# Set environment variables
export GEMINI_API_KEY="your-api-key"
export VIDEO_GENERATOR_URL="https://video-generator-etgrm7uwsa-uc.a.run.app"
export REPORT_GENERATOR_URL="https://report-generator-etgrm7uwsa-uc.a.run.app"
export ROLE_ASSIGNMENT_URL="https://role-assignment-etgrm7uwsa-uc.a.run.app"

# Deploy
gcloud run deploy agent-orchestrator \
  --source backend/agent-orchestrator \
  --region us-central1 \
  --set-env-vars GEMINI_API_KEY=$GEMINI_API_KEY,GCP_PROJECT_ID=santanu-hackathon \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2 \
  --timeout 600
```

### Verification

**Health Check**:
```bash
curl https://agent-orchestrator-201655262895.us-central1.run.app/health
```

**Expected Response**:
```json
{
  "status": "healthy",
  "service": "agent-orchestrator"
}
```

**Test Debate**:
```bash
curl -X POST https://agent-orchestrator-201655262895.us-central1.run.app/start-debate \
  -H "Content-Type: application/json" \
  -d '{"sessionId": "test-session-123"}'
```

### Monitoring

**Cloud Logging**:
```bash
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=agent-orchestrator" --limit 50
```

**Key Metrics to Monitor**:
- Request count
- Response latency
- Error rate
- Memory usage
- CPU usage
- Gemini API call count
- WebSocket connection count



---

## Troubleshooting

### Issue: Agents Not Responding

**Symptoms**:
- Debate stalls at a stage
- No agent messages generated
- Timeout errors

**Possible Causes**:
1. Gemini API key invalid or expired
2. Gemini API rate limit exceeded
3. Agent initialization failed
4. Network connectivity issues

**Solutions**:
```bash
# Check Gemini API key
echo $GEMINI_API_KEY

# Check agent loading logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=agent-orchestrator AND textPayload=~'Loading agents'" --limit 10

# Verify retry logic is working
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=agent-orchestrator AND textPayload=~'Retry attempt'" --limit 10

# Check for API errors
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=agent-orchestrator AND severity>=ERROR" --limit 20
```

### Issue: WebSocket Disconnections

**Symptoms**:
- Frontend not receiving real-time updates
- Connection drops frequently
- Messages not displayed

**Possible Causes**:
1. Cloud Run timeout (600s limit)
2. Network issues
3. Frontend reconnection logic missing
4. WebSocket connection limit reached

**Solutions**:
```javascript
// Implement reconnection logic on frontend
let ws;
let reconnectAttempts = 0;
const maxReconnectAttempts = 5;

function connect() {
  ws = new WebSocket(`wss://.../ courtroom/${sessionId}`);
  
  ws.onclose = () => {
    if (reconnectAttempts < maxReconnectAttempts) {
      reconnectAttempts++;
      setTimeout(connect, 1000 * reconnectAttempts);
    }
  };
  
  ws.onopen = () => {
    reconnectAttempts = 0;
  };
}
```

### Issue: Legal References Not Loading

**Symptoms**:
- Agents don't reference legal codes
- Empty legal_refs in prompts
- BigQuery errors in logs

**Possible Causes**:
1. BigQuery dataset not accessible
2. Table schema mismatch
3. Query syntax errors
4. Insufficient permissions

**Solutions**:
```bash
# Check BigQuery access
bq ls legal_db

# Verify table exists
bq show legal_db.ipc_sections

# Test query manually
bq query --use_legacy_sql=false "SELECT * FROM legal_db.ipc_sections LIMIT 5"

# Check service account permissions
gcloud projects get-iam-policy santanu-hackathon --flatten="bindings[].members" --filter="bindings.members:serviceAccount"
```

### Issue: Output Generation Not Triggered

**Symptoms**:
- Video/PDF status stuck at "generating"
- No video or PDF generated
- Outputs document not created

**Possible Causes**:
1. Service URLs incorrect
2. Video/Report Generator services down
3. Network timeout
4. Firestore write failed

**Solutions**:
```bash
# Check service URLs
echo $VIDEO_GENERATOR_URL
echo $REPORT_GENERATOR_URL

# Test service connectivity
curl $VIDEO_GENERATOR_URL/health
curl $REPORT_GENERATOR_URL/health

# Check trigger logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=agent-orchestrator AND textPayload=~'Output generation triggered'" --limit 10

# Manually trigger if needed
curl -X POST $VIDEO_GENERATOR_URL/generate-video \
  -H "Content-Type: application/json" \
  -d '{"sessionId": "session-123"}'
```

### Issue: Debate Takes Too Long

**Symptoms**:
- Debate exceeds 5 minutes
- Timeout errors
- Incomplete stages

**Possible Causes**:
1. Too many turns per stage
2. Slow Gemini API responses
3. Network latency
4. Too many witnesses/experts

**Solutions**:
```bash
# Reduce max turns per stage
export MAX_TURNS_PER_STAGE=5

# Check Gemini API response times
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=agent-orchestrator AND textPayload=~'Gemini API'" --limit 20

# Monitor stage durations
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=agent-orchestrator AND textPayload=~'Stage.*completed'" --limit 10
```

### Issue: Agent Release Failures

**Symptoms**:
- Dynamic agents not returned to pool
- Agent pool exhausted
- Subsequent cases fail to allocate agents

**Possible Causes**:
1. Role Assignment Service unreachable
2. Network timeout
3. Session ID mismatch
4. Service authentication issues

**Solutions**:
```bash
# Check Role Assignment Service
curl $ROLE_ASSIGNMENT_URL/health

# Manually release agents
curl -X POST $ROLE_ASSIGNMENT_URL/release-agents/session-123

# Check agent pool status
curl $ROLE_ASSIGNMENT_URL/agent-pool/status

# Reset agent pool if needed
# (Contact Role Assignment Service admin)
```

### Common Error Messages

**"Gemini client not configured"**:
- Cause: GEMINI_API_KEY not set
- Solution: Set environment variable in Cloud Run

**"Agent must be assigned a role"**:
- Cause: Dynamic agent not initialized properly
- Solution: Check dynamic_agent_allocations in Firestore

**"Failed to load agents"**:
- Cause: No agents found in Firestore for session
- Solution: Verify Role Assignment completed successfully

**"BigQuery query failed"**:
- Cause: Table not found or permissions issue
- Solution: Check BigQuery dataset and permissions

**"WebSocket send failed"**:
- Cause: Client disconnected
- Solution: Normal, client will reconnect

---

## Additional Resources

**Related Documentation**:
- [Parser Service Documentation](./01-parser-service-COMPLETE.md)
- [API Gateway Documentation](./02-api-gateway-COMPLETE.md)
- [Role Assignment Service Documentation](./04-role-assignment-COMPLETE.md)
- [Video Generator Documentation](./05-video-generator-COMPLETE.md)
- [Report Generator Documentation](./06-report-generator-COMPLETE.md)

**External References**:
- [Gemini API Documentation](https://ai.google.dev/docs)
- [FastAPI WebSocket Documentation](https://fastapi.tiangolo.com/advanced/websockets/)
- [Cloud Run Documentation](https://cloud.google.com/run/docs)
- [BigQuery Documentation](https://cloud.google.com/bigquery/docs)

---

*Service Version: 1.0.0*  
*Last Updated: Current Session*  
*Status: Production Ready*  
*Maintained by: LegalMind Development Team*
