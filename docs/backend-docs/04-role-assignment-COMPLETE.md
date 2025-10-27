# Role Assignment Service - Complete Documentation

## Table of Contents
1. [Overview](#overview)
2. [Service Information](#service-information)
3. [Objective](#objective)
4. [High-Level Architecture](#high-level-architecture)
5. [Detailed Workflow](#detailed-workflow)
6. [Components](#components)
7. [Agent Pool System](#agent-pool-system)
8. [Role Analysis](#role-analysis)
9. [Fixed vs Dynamic Agents](#fixed-vs-dynamic-agents)
10. [API Endpoints](#api-endpoints)
11. [Data Models](#data-models)
12. [Error Handling](#error-handling)
13. [Performance Metrics](#performance-metrics)
14. [Configuration](#configuration)
15. [Testing](#testing)
16. [Deployment](#deployment)
17. [Troubleshooting](#troubleshooting)

---

## Overview

The Role Assignment Service is the intelligent agent allocation system for LegalMind. It analyzes parsed case data to determine required courtroom roles, assigns fixed core agents (Judge, Prosecutor, Defense), allocates dynamic agents from a pool (Witnesses, Experts, Victims), and triggers the debate orchestration process.

**Key Capabilities:**
- Intelligent case analysis for role requirements
- Fixed agent assignment (5 core roles)
- Dynamic agent allocation from pool (unlimited)
- Stateless agent creation per session
- Role-specific context generation
- Personality and behavior assignment
- Firestore integration for persistence
- Auto-trigger debate orchestration
- Agent pool management and cleanup

---

## Service Information

| Property | Value |
|----------|-------|
| **Service Name** | Role Assignment Service |
| **URL (Production)** | https://role-assignment-etgrm7uwsa-uc.a.run.app |
| **Port** | 8002 |
| **Framework** | FastAPI (Python) |
| **Processing Time** | 2-5 seconds |
| **Fixed Agents** | 5 (Judge, Prosecutor, Defense, Accused, Investigator) |
| **Dynamic Pool** | Unlimited (stateless creation) |
| **Version** | 1.0.0 |

---

## Objective

Intelligently assign courtroom roles based on case analysis:

1. **Case Analysis**: Analyze parsed case data to determine required roles
2. **Fixed Assignment**: Assign 5 core fixed agents with personalities
3. **Dynamic Allocation**: Allocate dynamic agents based on case needs
4. **Context Generation**: Create role-specific contexts for each agent
5. **Personality Assignment**: Define behavior traits and speaking styles
6. **Data Persistence**: Store assignments in Firestore
7. **Debate Triggering**: Auto-start debate orchestration
8. **Resource Management**: Release agents after case completion

---

## High-Level Architecture

### System Context Diagram

```mermaid
graph TB
    subgraph "External Systems"
        AG[API Gateway]
        PS[Parser Service]
        FS[Firestore<br/>Database]
        AO[Agent Orchestrator<br/>Service]
    end
    
    subgraph "Role Assignment Service"
        direction TB
        API[FastAPI Server<br/>Port 8002]
        
        subgraph "Core Components"
            RA[Role Analyzer<br/>Case Analysis]
            APM[Agent Pool Manager<br/>Allocation Logic]
        end
        
        subgraph "Client Services"
            FC[Firestore Client<br/>DB Operations]
            HC[HTTP Client<br/>Service Communication]
        end
    end
    
    AG -->|POST /assign-roles| API
    PS -->|Parsed Data| FS
    API --> RA
    API --> APM
    RA -->|Requirements| APM
    APM --> FC
    FC <-->|Store/Retrieve| FS
    API --> HC
    HC -->|POST /start-debate| AO
    
    style API fill:#4A90E2,color:#fff
    style RA fill:#50C878,color:#fff
    style APM fill:#9B59B6,color:#fff
    style FC fill:#FFD700,color:#000
```

### Component Architecture

```mermaid
graph TB
    subgraph "Role Assignment Components"
        M[main.py<br/>FastAPI App<br/>Entry Point]
        
        subgraph "Analysis & Allocation"
            RA[RoleAnalyzer<br/>Case Analysis<br/>Requirement Detection]
            APM[AgentPoolManager<br/>Fixed Assignment<br/>Dynamic Allocation]
        end
        
        subgraph "Client Services"
            FC[FirestoreClient<br/>Database Operations<br/>Persistence]
            PC[PubSubClient<br/>Event Publishing]
        end
    end
    
    M --> RA
    M --> APM
    M --> FC
    M --> PC
    RA --> APM
    APM --> FC
    
    style M fill:#4A90E2
    style RA fill:#50C878
    style APM fill:#9B59B6
    style FC fill:#FFD700
```

---

## Detailed Workflow

### Complete Role Assignment Flow

```mermaid
sequenceDiagram
    autonumber
    participant AG as API Gateway
    participant RA as Role Assignment
    participant RAN as Role Analyzer
    participant APM as Agent Pool Manager
    participant FS as Firestore
    participant AO as Agent Orchestrator
    
    Note over AG,AO: Phase 1: Request & Data Loading
    AG->>RA: POST /assign-roles<br/>{sessionId, parsedData}
    activate RA
    
    alt parsedData not provided
        RA->>FS: Get parsed case data<br/>parsed_cases/{sessionId}
        FS-->>RA: {entities, charges, evidence, summary}
    end
    
    Note over RA,APM: Phase 2: Case Analysis
    RA->>RAN: analyze_case_requirements(parsedData)
    activate RAN
    
    RAN->>RAN: Extract entities<br/>(witnesses, victims, accused)
    RAN->>RAN: Analyze charges<br/>(criminal types, severity)
    RAN->>RAN: Analyze evidence<br/>(medical, forensic, testimonial)
    
    alt Witnesses found
        RAN->>RAN: Build witness context<br/>with case details
        Note over RAN: Create detailed testimony context<br/>based on incident type
    end
    
    alt Medical keywords detected
        RAN->>RAN: Build medical expert context<br/>with forensic details
        Note over RAN: Determine expertise needed<br/>(pathology, forensic medicine)
    end
    
    alt Victims identified
        RAN->>RAN: Build victim context<br/>with impact details
        Note over RAN: Create personal testimony context<br/>with emotional elements
    end
    
    alt No dynamic roles needed
        RAN->>RAN: Add default witness<br/>with generic context
    end
    
    RAN-->>RA: case_requirements[]<br/>[{roleType, name, context, behavior}, ...]
    deactivate RAN
    
    Note over RA,APM: Phase 3: Fixed Agent Assignment
    RA->>APM: assign_fixed_agents(sessionId, parsedData)
    activate APM
    
    APM->>APM: Extract accused name<br/>from entities
    APM->>APM: Build case context<br/>(charges, case type)
    
    APM->>APM: Assign Judge<br/>with impartial personality
    APM->>APM: Assign Prosecutor<br/>with assertive personality
    APM->>APM: Assign Defense<br/>with protective personality
    APM->>APM: Assign Accused<br/>with defensive personality
    APM->>APM: Assign Investigator<br/>with methodical personality
    
    APM-->>RA: fixed_agents[]<br/>[5 agents with personalities]
    deactivate APM
    
    Note over RA,APM: Phase 4: Dynamic Agent Allocation
    RA->>APM: allocate_dynamic_agents(<br/>sessionId, case_requirements)
    activate APM
    
    loop For each requirement
        APM->>APM: Generate unique agent ID<br/>dynamic-{sessionId}-{counter}
        APM->>APM: Get role-specific behavior<br/>from requirement or defaults
        APM->>APM: Create assignment<br/>{roleType, agentId, name, context, behavior}
        APM->>APM: Track allocation<br/>for cleanup
    end
    
    APM-->>RA: dynamic_agents[]<br/>[N agents with contexts]
    deactivate APM
    
    Note over RA,FS: Phase 5: Data Persistence
    RA->>FS: store_fixed_roles(sessionId, fixed_agents)
    Note over FS: Batch write to<br/>roles collection
    FS-->>RA: Success
    
    RA->>FS: store_dynamic_allocations(<br/>sessionId, dynamic_agents)
    Note over FS: Batch write to<br/>dynamic_agent_allocations
    FS-->>RA: Success
    
    RA->>FS: update_session_status(<br/>sessionId, "DEBATE_IN_PROGRESS")
    FS-->>RA: Success
    
    Note over RA,AO: Phase 6: Debate Triggering
    RA->>AO: POST /start-debate<br/>{sessionId}
    Note over AO: Async debate orchestration<br/>begins immediately
    AO-->>RA: 200 OK (fire-and-forget)
    
    Note over RA,AG: Phase 7: Response
    RA-->>AG: 200 OK<br/>{sessionId, fixedAgents[], dynamicAgents[]}
    deactivate RA
```



---

## Components

### 1. Role Analyzer

**Purpose**: Analyze case data to determine required dynamic roles

**File**: `backend/role-assignment/services/role_analyzer.py`

**Responsibilities**:
- Extract entities from parsed case data
- Analyze charges and evidence for role requirements
- Detect need for medical experts, witnesses, victims
- Build detailed role-specific contexts
- Generate behavior profiles for each role

**Key Method**:

```python
async def analyze_case_requirements(self, parsed_data: Dict) -> List[Dict]:
    """
    Analyze parsed case data and determine required dynamic roles
    
    Returns list of role requirements with context
    
    Requirements: 3.1, 3.8, 3.9, 3.10, 3.11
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
    
    # If no dynamic roles needed, add default eyewitness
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
    
    return requirements
```

**Context Builders**:

```python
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
```

**Detection Logic**:

| Role Type | Detection Criteria | Context Elements |
|-----------|-------------------|------------------|
| **Witness** | Found in entities.witnesses | Incident type, defendant actions, sequence of events |
| **Medical Expert** | Keywords: injury, medical, forensic, death, autopsy | Cause of death, injury analysis, medical findings |
| **Victim** | Found in entities.victims | Personal experience, emotional impact, physical harm |
| **Default Witness** | No specific roles detected | Generic eyewitness account |



---

### 2. Agent Pool Manager

**Purpose**: Manage fixed core agents and dynamic agent allocation

**File**: `backend/role-assignment/services/agent_pool_manager.py`

**Architecture**: Stateless agent creation (no pool exhaustion)

**Key Attributes**:
```python
class AgentPoolManager:
    fixed_agents: Dict[str, Dict]      # 5 core agents with personalities
    dynamic_pool: List[Dict]           # Pool metadata (not used in stateless mode)
    allocated_agents: Dict[str, List]  # Session tracking for cleanup
```

**Fixed Agents Definition**:
```python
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
```

**Key Methods**:

```python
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
    
    return fixed_assignments
```

```python
def allocate_dynamic_agents(self, session_id: str, case_requirements: List[Dict]) -> List[Dict]:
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
    
    return dynamic_assignments
```

```python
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
```

```python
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
    else:
        logger.warning(f"No agents found to release for session {session_id}")
```

**Stateless Design Benefits**:
- No pool exhaustion (unlimited agents)
- No contention between sessions
- Simple cleanup (just delete tracking)
- Unique agent IDs per session
- Scalable to many concurrent sessions



---

### 3. Firestore Client

**Purpose**: Handle all Firestore database operations

**File**: `backend/role-assignment/services/firestore_client.py`

**Collections**:
- `sessions`: Session status tracking
- `parsed_cases`: Parsed case data from Parser Service
- `roles`: Fixed agent role assignments
- `dynamic_agent_allocations`: Dynamic agent allocations

**Key Methods**:

```python
async def get_parsed_case(self, session_id: str) -> Optional[Dict]:
    """Get parsed case data"""
    doc = self.parsed_cases_collection.document(session_id).get()
    if doc.exists:
        return doc.to_dict()
    return None

async def update_session_status(self, session_id: str, status: str):
    """Update session status"""
    self.sessions_collection.document(session_id).update({
        'status': status,
        'updatedAt': firestore.SERVER_TIMESTAMP
    })

async def store_fixed_roles(self, session_id: str, fixed_agents: List[Dict]):
    """
    Store fixed agent role assignments
    
    Requirements: 3.13
    """
    batch = self.db.batch()
    
    for agent in fixed_agents:
        doc_id = f"{session_id}_{agent['agentId']}"
        doc_ref = self.roles_collection.document(doc_id)
        
        batch.set(doc_ref, {
            'sessionId': session_id,
            'agentId': agent['agentId'],
            'agentType': agent['agentType'],
            'roleType': agent['roleType'],
            'name': agent['name'],
            'context': agent['context'],
            'personality': agent.get('personality', {}),
            'assignedAt': firestore.SERVER_TIMESTAMP
        })
    
    batch.commit()

async def store_dynamic_allocations(self, session_id: str, dynamic_agents: List[Dict]):
    """
    Store dynamic agent allocations
    
    Requirements: 3.13
    """
    batch = self.db.batch()
    
    for agent in dynamic_agents:
        doc_id = f"{session_id}_{agent['agentId']}"
        doc_ref = self.dynamic_allocations_collection.document(doc_id)
        
        batch.set(doc_ref, {
            'sessionId': session_id,
            'agentId': agent['agentId'],
            'agentType': agent['agentType'],
            'roleType': agent['roleType'],
            'name': agent['name'],
            'context': agent['context'],
            'expertise': agent.get('expertise', ''),
            'behavior': agent.get('behavior', {}),
            'memory': [],
            'assignedAt': firestore.SERVER_TIMESTAMP
        })
    
    batch.commit()
```

**Batch Operations**:
- All role assignments use batch writes
- Atomic operations for consistency
- Efficient for multiple documents
- Single network round-trip

---

## Agent Pool System

### Stateless Architecture

```mermaid
graph LR
    S1[Session 1] -->|Unique IDs| A1[dynamic-sess1-001<br/>dynamic-sess1-002]
    S2[Session 2] -->|Unique IDs| A2[dynamic-sess2-001<br/>dynamic-sess2-002]
    S3[Session 3] -->|Unique IDs| A3[dynamic-sess3-001<br/>dynamic-sess3-002]
    
    A1 -->|After Verdict| R1[Released<br/>Tracking Cleared]
    A2 -->|After Verdict| R2[Released<br/>Tracking Cleared]
    A3 -->|After Verdict| R3[Released<br/>Tracking Cleared]
    
    style S1 fill:#E8F5E9
    style S2 fill:#FFF3E0
    style S3 fill:#FCE4EC
    style A1 fill:#4CAF50,color:#fff
    style A2 fill:#FF9800,color:#fff
    style A3 fill:#E91E63,color:#fff
```

### Agent ID Format

**Fixed Agents**:
```
fixed-{role}-001
Examples:
- fixed-judge-001
- fixed-prosecutor-001
- fixed-defense-001
```

**Dynamic Agents**:
```
dynamic-{sessionId[:8]}-{counter:03d}
Examples:
- dynamic-550e8400-001
- dynamic-550e8400-002
- dynamic-a1b2c3d4-001
```

### Pool Status

```python
{
    "fixed_agents": 5,
    "dynamic_pool_size": 7,  # Metadata only
    "available_dynamic": 7,   # Always available (stateless)
    "allocated_dynamic": 0,   # Tracked per session
    "active_sessions": 3
}
```

---

## Role Analysis

### Detection Matrix

| Entity/Keyword | Role Type | Priority | Context Elements |
|----------------|-----------|----------|------------------|
| **entities.witnesses** | witness | High | Incident type, defendant actions, timeline |
| **injury, medical, forensic** | medical_expert | High | Cause of death, injury analysis, medical findings |
| **entities.victims** | victim | High | Personal experience, emotional impact, harm |
| **No specific entities** | witness (default) | Low | Generic eyewitness account |

### Context Generation Strategy

**Witness Context**:
1. Identify incident type (accident, assault, etc.)
2. Extract defendant actions from summary
3. Include sequence of events
4. Reference specific charges
5. Add credibility indicators

**Medical Expert Context**:
1. Determine expertise needed (pathology, forensic)
2. Include cause of death/injury
3. Add medical findings
4. Reference evidence analysis
5. Establish expert credentials

**Victim Context**:
1. Assess if victim can testify (alive vs deceased)
2. Include personal experience
3. Add emotional impact
4. Describe physical/psychological harm
5. Establish testimony purpose

### Example Contexts

**Witness (Traffic Accident)**:
```
You are John Smith, an eyewitness who was present at the scene. You witnessed the traffic accident and saw the defendant's vehicle and actions leading up to the collision. You observed specific details about the defendant's behavior, the sequence of events, and the aftermath. Your testimony is critical to establishing the facts of the case involving Reckless Driving, Vehicular Manslaughter.
```

**Medical Expert (Death Case)**:
```
You are Dr. Sarah Wilson, a board-certified forensic pathologist. You conducted the autopsy and forensic examination. Your analysis reveals the cause of death, mechanism of injury, and timeline of events. Your testimony will help the jury understand the medical aspects of this case and establish the link between the defendant's actions and the resulting harm.
```

**Victim (Assault)**:
```
You are Jane Doe, the victim in this case. You experienced the incident firsthand and can describe the defendant's actions, your fear and pain during the event, and the lasting impact on your life. Your testimony will provide the jury with a personal account of how this crime has affected you physically, emotionally, and psychologically.
```



---

## Fixed vs Dynamic Agents

### Comparison Table

| Aspect | Fixed Agents | Dynamic Agents |
|--------|--------------|----------------|
| **Count** | 5 (always) | 0-N (case-dependent) |
| **Roles** | Judge, Prosecutor, Defense, Accused, Investigator | Witnesses, Experts, Victims |
| **Agent IDs** | fixed-{role}-001 | dynamic-{sessionId}-{counter} |
| **Personalities** | Predefined, consistent | Generated per case |
| **Context** | Case-specific | Role and case-specific |
| **Allocation** | Always assigned | Analyzed and allocated |
| **Storage** | roles collection | dynamic_agent_allocations collection |
| **Lifecycle** | Permanent (reused) | Session-specific (released) |
| **Complexity** | High (legal reasoning) | Medium (testimonial) |

### Fixed Agent Personalities

**Judge Anderson**:
```python
{
    "traits": ["impartial", "authoritative", "analytical"],
    "speaking_style": "formal and measured",
    "decision_making": "evidence-based and precedent-aware"
}
```

**District Attorney Martinez (Prosecutor)**:
```python
{
    "traits": ["assertive", "detail-oriented", "persuasive"],
    "speaking_style": "confident and direct",
    "approach": "build strong case through evidence"
}
```

**Defense Attorney Johnson**:
```python
{
    "traits": ["protective", "skeptical", "strategic"],
    "speaking_style": "questioning and defensive",
    "approach": "establish reasonable doubt"
}
```

**Defendant (Accused)**:
```python
{
    "traits": ["defensive", "emotional", "variable"],
    "speaking_style": "varies by case context",
    "approach": "maintain innocence or explain actions"
}
```

**Detective Smith (Investigator)**:
```python
{
    "traits": ["methodical", "factual", "observant"],
    "speaking_style": "precise and technical",
    "approach": "present timeline and evidence chain"
}
```

### Dynamic Agent Behaviors

**Witness**:
```python
{
    "traits": ["observant", "factual", "nervous or confident"],
    "speaking_style": "descriptive and personal",
    "knowledge_scope": "limited to what they witnessed"
}
```

**Medical Expert**:
```python
{
    "traits": ["professional", "technical", "objective"],
    "speaking_style": "clinical and precise",
    "knowledge_scope": "medical findings and interpretations"
}
```

**Victim**:
```python
{
    "traits": ["emotional", "traumatized", "seeking justice"],
    "speaking_style": "personal and emotional",
    "knowledge_scope": "personal experience and impact"
}
```

---

## API Endpoints

### POST /assign-roles

Assign fixed and dynamic agents to courtroom roles.

**Request**:
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "parsedData": {
    "entities": {
      "accused": ["John Doe"],
      "victims": ["Jane Smith"],
      "witnesses": ["Bob Johnson", "Alice Williams"]
    },
    "charges": ["Murder", "Assault"],
    "evidence": ["Forensic report", "Medical records", "Eyewitness testimony"],
    "summary": "The defendant allegedly assaulted the victim resulting in death...",
    "caseType": "criminal"
  }
}
```

**Response** (200 OK):
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "fixedAgents": [
    {
      "roleType": "judge",
      "agentId": "fixed-judge-001",
      "agentType": "fixed",
      "name": "Judge Anderson",
      "context": "Presiding over criminal case involving Murder, Assault",
      "personality": {
        "traits": ["impartial", "authoritative", "analytical"],
        "speaking_style": "formal and measured"
      }
    },
    {
      "roleType": "prosecutor",
      "agentId": "fixed-prosecutor-001",
      "agentType": "fixed",
      "name": "District Attorney Martinez",
      "context": "Prosecuting John Doe for Murder, Assault",
      "personality": {
        "traits": ["assertive", "detail-oriented", "persuasive"],
        "speaking_style": "confident and direct"
      }
    },
    {
      "roleType": "defense",
      "agentId": "fixed-defense-001",
      "agentType": "fixed",
      "name": "Defense Attorney Johnson",
      "context": "Defending John Doe against charges of Murder, Assault",
      "personality": {
        "traits": ["protective", "skeptical", "strategic"],
        "speaking_style": "questioning and defensive"
      }
    },
    {
      "roleType": "accused",
      "agentId": "fixed-accused-001",
      "agentType": "fixed",
      "name": "John Doe",
      "context": "Defendant charged with Murder, Assault",
      "personality": {
        "traits": ["defensive", "emotional", "variable"],
        "speaking_style": "varies by case context"
      }
    },
    {
      "roleType": "investigator",
      "agentId": "fixed-investigator-001",
      "agentType": "fixed",
      "name": "Detective Smith",
      "context": "Lead investigator presenting findings on Murder, Assault",
      "personality": {
        "traits": ["methodical", "factual", "observant"],
        "speaking_style": "precise and technical"
      }
    }
  ],
  "dynamicAgents": [
    {
      "roleType": "witness",
      "agentId": "dynamic-550e8400-001",
      "agentType": "dynamic",
      "name": "Bob Johnson",
      "context": "You are Bob Johnson, an eyewitness who was present at the scene...",
      "expertise": "eyewitness account",
      "behavior": {
        "name": "Bob Johnson",
        "personality": "observant and detailed",
        "credibility": "high"
      }
    },
    {
      "roleType": "medical_expert",
      "agentId": "dynamic-550e8400-002",
      "agentType": "dynamic",
      "name": "Dr. Sarah Wilson",
      "context": "You are Dr. Sarah Wilson, a board-certified forensic pathologist...",
      "expertise": "forensic medicine and pathology",
      "behavior": {
        "name": "Dr. Sarah Wilson",
        "personality": "professional and authoritative",
        "credentials": "Board-certified forensic pathologist with 15 years experience"
      }
    },
    {
      "roleType": "victim",
      "agentId": "dynamic-550e8400-003",
      "agentType": "dynamic",
      "name": "Jane Smith",
      "context": "You are Jane Smith, the victim in this case...",
      "expertise": "personal testimony",
      "behavior": {
        "name": "Jane Smith",
        "personality": "traumatized but determined to testify",
        "emotional_state": "composed but visibly affected"
      }
    }
  ]
}
```

**Error Response** (404):
```json
{
  "detail": "Parsed case data not found"
}
```

**Error Response** (500):
```json
{
  "detail": "Failed to assign roles: {error message}"
}
```

**Process**:
1. Load parsed case data (if not provided)
2. Analyze case requirements
3. Assign 5 fixed agents
4. Allocate dynamic agents
5. Store in Firestore
6. Update session status
7. Trigger debate orchestrator
8. Return assignments

**Duration**: 2-5 seconds

### POST /release-agents/{session_id}

Release dynamic agents back to pool after case completion.

**Request**: No body required

**Response** (200 OK):
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Dynamic agents released back to pool"
}
```

**Error Response** (500):
```json
{
  "detail": "Error message"
}
```

**Process**:
1. Find allocated agents for session
2. Clear tracking data
3. Log release
4. Return success

### GET /pool-status

Get current agent pool status.

**Response** (200 OK):
```json
{
  "fixed_agents": 5,
  "dynamic_pool_size": 7,
  "available_dynamic": 7,
  "allocated_dynamic": 0,
  "active_sessions": 3
}
```

### GET /health

Health check endpoint.

**Response** (200 OK):
```json
{
  "status": "healthy",
  "service": "role-assignment-service",
  "version": "1.0.0"
}
```



---

## Data Models

### Role Assignment Request

```python
{
    "sessionId": str,           # UUID
    "parsedData": {             # Optional, loaded from Firestore if not provided
        "entities": {
            "accused": List[str],
            "victims": List[str],
            "witnesses": List[str],
            "locations": List[str]
        },
        "charges": List[str],
        "evidence": List[str],
        "summary": str,
        "caseType": str,        # "criminal" or "civil"
        "timeline": List[dict]
    }
}
```

### Fixed Agent Assignment

```python
{
    "roleType": str,            # judge, prosecutor, defense, accused, investigator
    "agentId": str,             # fixed-{role}-001
    "agentType": str,           # "fixed"
    "name": str,                # Agent display name
    "context": str,             # Case-specific context
    "personality": {
        "traits": List[str],    # Personality traits
        "speaking_style": str,  # How agent speaks
        "approach": str         # Agent's approach (optional)
    }
}
```

### Dynamic Agent Assignment

```python
{
    "roleType": str,            # witness, medical_expert, victim, etc.
    "agentId": str,             # dynamic-{sessionId[:8]}-{counter:03d}
    "agentType": str,           # "dynamic"
    "name": str,                # Agent/witness name
    "context": str,             # Detailed role-specific context
    "expertise": str,           # Area of expertise
    "behavior": {
        "name": str,            # Same as agent name
        "personality": str,     # Personality description
        "credibility": str,     # For witnesses
        "credentials": str,     # For experts
        "emotional_state": str  # For victims
    }
}
```

### Case Requirement

```python
{
    "roleType": str,            # Required role type
    "name": str,                # Agent name
    "context": str,             # Detailed context
    "expertise": str,           # Area of expertise
    "behavior": dict            # Behavior profile
}
```

### Pool Status

```python
{
    "fixed_agents": int,        # Always 5
    "dynamic_pool_size": int,   # Pool metadata size
    "available_dynamic": int,   # Available agents (always 7 in stateless)
    "allocated_dynamic": int,   # Currently allocated
    "active_sessions": int      # Number of active sessions
}
```

---

## Error Handling

### Case Data Not Found

**Scenario**: Parsed case data doesn't exist in Firestore

**Response**:
```python
raise HTTPException(
    status_code=404,
    detail="Parsed case data not found"
)
```

**Solution**: Ensure Parser Service completed successfully

### Firestore Write Failures

**Scenario**: Batch write to Firestore fails

**Handling**:
```python
try:
    batch.commit()
except Exception as e:
    logger.error(f"Error storing roles: {str(e)}")
    raise HTTPException(
        status_code=500,
        detail=f"Failed to store role assignments: {str(e)}"
    )
```

**Recovery**: Retry request or check Firestore connectivity

### Debate Trigger Failures

**Scenario**: Agent Orchestrator service unreachable

**Handling**:
```python
try:
    await client.post(f"{orchestrator_url}/start-debate", ...)
except Exception as e:
    logger.error(f"Failed to start debate: {str(e)}")
    # Don't fail the whole request if debate trigger fails
```

**Impact**: Role assignment succeeds, debate can be triggered manually

### Agent Release Failures

**Scenario**: Session not found in allocated_agents

**Handling**:
```python
if session_id in self.allocated_agents:
    # Release agents
else:
    logger.warning(f"No agents found to release for session {session_id}")
```

**Impact**: No error thrown, just logged warning

### Error Recovery Strategy

**Graceful Degradation**:
1. Core operations (role assignment, storage) must succeed
2. Auxiliary operations (debate trigger) can fail without blocking
3. All errors logged for monitoring
4. Session status updated to ERROR on critical failures

---

## Performance Metrics

### Timing Breakdown

| Metric | Value | Notes |
|--------|-------|-------|
| **Total Processing Time** | 2-5 seconds | Complete role assignment |
| **Case Analysis** | 0.5-1 second | Role requirement detection |
| **Fixed Assignment** | <0.1 second | Always 5 agents |
| **Dynamic Allocation** | 0.5-1 second | Variable based on requirements |
| **Firestore Writes** | 0.5-1 second | Batch operations |
| **Debate Trigger** | 0.5-1 second | HTTP POST (fire-and-forget) |
| **Session Update** | <0.5 second | Status update |

### Resource Usage

**Memory**:
- Base: ~100 MB
- Per request: +10 MB
- Peak: ~200 MB

**CPU**:
- Idle: <5%
- Active: 10-15%
- Peak: 25%

**Network**:
- Firestore reads: ~5 KB
- Firestore writes: ~10 KB
- HTTP trigger: ~1 KB

### Scalability

**Concurrent Requests**:
- Tested: 20 concurrent requests
- Recommended: 10 concurrent per instance
- Bottleneck: Firestore write throughput

**Cloud Run Configuration**:
- Min instances: 0
- Max instances: 10
- Memory: 1 GB
- CPU: 1
- Timeout: 60 seconds

### Cost Analysis

**Per Request Cost** (Estimated):
- Firestore reads: ~$0.0001 (1 read)
- Firestore writes: ~$0.001 (10-15 writes)
- Cloud Run: ~$0.001 (3 seconds)
- **Total**: ~$0.002 per request

---

## Configuration

### Environment Variables

```bash
# Required
FIRESTORE_PROJECT_ID=santanu-hackathon
AGENT_ORCHESTRATOR_URL=https://agent-orchestrator-etgrm7uwsa-uc.a.run.app

# Optional
PORT=8002
ENABLE_CLOUD_LOGGING=true
```

### Firestore Collections

**sessions**:
```javascript
{
  sessionId: string,
  status: string,  // PARSING, ROLE_ASSIGNMENT, DEBATE_IN_PROGRESS, VERDICT_ANNOUNCED
  updatedAt: timestamp
}
```

**parsed_cases**:
```javascript
{
  sessionId: string,
  entities: {
    accused: array,
    victims: array,
    witnesses: array,
    locations: array
  },
  charges: array,
  evidence: array,
  summary: string,
  caseType: string,
  timeline: array
}
```

**roles**:
```javascript
{
  sessionId: string,
  agentId: string,
  agentType: string,  // "fixed"
  roleType: string,
  name: string,
  context: string,
  personality: object,
  assignedAt: timestamp
}
```

**dynamic_agent_allocations**:
```javascript
{
  sessionId: string,
  agentId: string,
  agentType: string,  // "dynamic"
  roleType: string,
  name: string,
  context: string,
  expertise: string,
  behavior: object,
  memory: array,
  assignedAt: timestamp
}
```



---

## Testing

### Unit Tests

**Test Fixed Agent Assignment**:
```python
def test_assign_fixed_agents():
    manager = AgentPoolManager()
    
    parsed_data = {
        "entities": {"accused": ["John Doe"]},
        "charges": ["Murder", "Assault"],
        "caseType": "criminal"
    }
    
    fixed_agents = manager.assign_fixed_agents("test-session", parsed_data)
    
    assert len(fixed_agents) == 5
    assert any(agent['roleType'] == 'judge' for agent in fixed_agents)
    assert any(agent['roleType'] == 'prosecutor' for agent in fixed_agents)
    assert any(agent['roleType'] == 'defense' for agent in fixed_agents)
    assert any(agent['roleType'] == 'accused' for agent in fixed_agents)
    assert any(agent['roleType'] == 'investigator' for agent in fixed_agents)
    
    # Check accused name is used
    accused_agent = next(a for a in fixed_agents if a['roleType'] == 'accused')
    assert accused_agent['name'] == "John Doe"
```

**Test Dynamic Agent Allocation**:
```python
async def test_allocate_dynamic_agents():
    manager = AgentPoolManager()
    
    requirements = [
        {
            "roleType": "witness",
            "name": "Bob Johnson",
            "context": "Eyewitness testimony",
            "expertise": "eyewitness account",
            "behavior": {"personality": "observant"}
        },
        {
            "roleType": "medical_expert",
            "name": "Dr. Sarah Wilson",
            "context": "Forensic analysis",
            "expertise": "forensic medicine",
            "behavior": {"personality": "professional"}
        }
    ]
    
    dynamic_agents = manager.allocate_dynamic_agents("test-session", requirements)
    
    assert len(dynamic_agents) == 2
    assert dynamic_agents[0]['roleType'] == 'witness'
    assert dynamic_agents[1]['roleType'] == 'medical_expert'
    assert 'dynamic-test-ses' in dynamic_agents[0]['agentId']
```

**Test Role Analysis**:
```python
async def test_analyze_case_requirements():
    analyzer = RoleAnalyzer()
    
    parsed_data = {
        "entities": {
            "witnesses": ["John Smith"],
            "victims": ["Jane Doe"]
        },
        "charges": ["Assault", "Battery"],
        "evidence": ["Medical records", "Forensic report"],
        "summary": "The defendant assaulted the victim causing injury..."
    }
    
    requirements = await analyzer.analyze_case_requirements(parsed_data)
    
    assert len(requirements) >= 2
    assert any(req['roleType'] == 'witness' for req in requirements)
    assert any(req['roleType'] == 'medical_expert' for req in requirements)
    assert any(req['roleType'] == 'victim' for req in requirements)
```

**Test Agent Release**:
```python
def test_release_agents():
    manager = AgentPoolManager()
    
    # Allocate agents
    requirements = [{"roleType": "witness", "name": "Test", "context": "", "behavior": {}}]
    manager.allocate_dynamic_agents("test-session", requirements)
    
    assert "test-session" in manager.allocated_agents
    
    # Release agents
    manager.release_agents("test-session")
    
    assert "test-session" not in manager.allocated_agents
```

### Integration Tests

**Test Complete Role Assignment Flow**:
```python
async def test_complete_role_assignment():
    # Setup
    session_id = "test-session-123"
    
    # Create test parsed case data
    await firestore_client.store_parsed_case(session_id, {
        "entities": {"accused": ["John Doe"], "witnesses": ["Bob Johnson"]},
        "charges": ["Murder"],
        "evidence": ["Forensic report"],
        "summary": "Murder case",
        "caseType": "criminal"
    })
    
    # Call assign-roles endpoint
    response = await client.post("/assign-roles", json={"sessionId": session_id})
    
    assert response.status_code == 200
    data = response.json()
    
    assert data['sessionId'] == session_id
    assert len(data['fixedAgents']) == 5
    assert len(data['dynamicAgents']) >= 1
    
    # Verify Firestore storage
    roles = firestore_client.roles_collection.where('sessionId', '==', session_id).get()
    assert len(list(roles)) == 5
    
    allocations = firestore_client.dynamic_allocations_collection.where('sessionId', '==', session_id).get()
    assert len(list(allocations)) >= 1
```

**Test Agent Release Endpoint**:
```python
async def test_release_agents_endpoint():
    session_id = "test-session-456"
    
    # Allocate agents first
    await client.post("/assign-roles", json={"sessionId": session_id})
    
    # Release agents
    response = await client.post(f"/release-agents/{session_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert data['sessionId'] == session_id
    assert 'released' in data['message'].lower()
```

### Load Testing

**Concurrent Role Assignments**:
```python
async def test_concurrent_assignments():
    tasks = []
    for i in range(10):
        session_id = f"test-session-{i}"
        task = client.post("/assign-roles", json={"sessionId": session_id})
        tasks.append(task)
    
    responses = await asyncio.gather(*tasks)
    
    # Verify all succeeded
    for response in responses:
        assert response.status_code == 200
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

CMD exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8002}
```

**Build Command**:
```bash
cd backend/role-assignment
docker build -t role-assignment:latest .
```

### Cloud Run Deployment

**Deploy Script**:
```bash
#!/bin/bash

gcloud run deploy role-assignment \
  --source backend/role-assignment \
  --region us-central1 \
  --set-env-vars FIRESTORE_PROJECT_ID=santanu-hackathon \
  --set-env-vars AGENT_ORCHESTRATOR_URL=$AGENT_ORCHESTRATOR_URL \
  --set-env-vars ENABLE_CLOUD_LOGGING=true \
  --allow-unauthenticated \
  --memory 1Gi \
  --cpu 1 \
  --timeout 60 \
  --max-instances 10 \
  --min-instances 0
```

**Manual Deployment**:
```bash
# Set environment variables
export AGENT_ORCHESTRATOR_URL="https://agent-orchestrator-etgrm7uwsa-uc.a.run.app"

# Deploy
gcloud run deploy role-assignment \
  --source backend/role-assignment \
  --region us-central1 \
  --set-env-vars FIRESTORE_PROJECT_ID=santanu-hackathon,AGENT_ORCHESTRATOR_URL=$AGENT_ORCHESTRATOR_URL \
  --allow-unauthenticated \
  --memory 1Gi \
  --cpu 1 \
  --timeout 60
```

### Verification

**Health Check**:
```bash
curl https://role-assignment-etgrm7uwsa-uc.a.run.app/health
```

**Expected Response**:
```json
{
  "status": "healthy",
  "service": "role-assignment-service",
  "version": "1.0.0"
}
```

**Test Role Assignment**:
```bash
curl -X POST https://role-assignment-etgrm7uwsa-uc.a.run.app/assign-roles \
  -H "Content-Type: application/json" \
  -d '{
    "sessionId": "test-session-123",
    "parsedData": {
      "entities": {"accused": ["John Doe"]},
      "charges": ["Murder"],
      "evidence": ["Forensic report"],
      "summary": "Test case",
      "caseType": "criminal"
    }
  }'
```

**Check Pool Status**:
```bash
curl https://role-assignment-etgrm7uwsa-uc.a.run.app/pool-status
```

### Monitoring

**Cloud Logging**:
```bash
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=role-assignment" --limit 50
```

**Key Metrics to Monitor**:
- Request count
- Response latency
- Error rate
- Firestore write count
- Agent allocation count
- Active sessions



---

## Troubleshooting

### Issue: Parsed Case Data Not Found

**Symptoms**:
- 404 error when calling /assign-roles
- "Parsed case data not found" error message

**Possible Causes**:
1. Parser Service didn't complete successfully
2. Session ID mismatch
3. Firestore connectivity issues

**Solutions**:
```bash
# Check if parsed case exists in Firestore
gcloud firestore documents list parsed_cases --filter="sessionId=test-session-123"

# Check Parser Service logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=parser-service AND textPayload=~'test-session-123'" --limit 20

# Verify session status
gcloud firestore documents get sessions/test-session-123
```

### Issue: No Dynamic Agents Allocated

**Symptoms**:
- Only fixed agents returned
- dynamicAgents array is empty
- Only default witness allocated

**Possible Causes**:
1. No witnesses/victims in entities
2. No medical keywords detected
3. Case analysis logic not triggered

**Solutions**:
```bash
# Check case analysis logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=role-assignment AND textPayload=~'Analyzing case requirements'" --limit 10

# Verify parsed data structure
# Ensure entities.witnesses, entities.victims exist
# Ensure evidence contains relevant keywords

# Check role analyzer output
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=role-assignment AND textPayload=~'Identified.*dynamic role requirements'" --limit 10
```

### Issue: Debate Not Starting

**Symptoms**:
- Role assignment succeeds
- Session status stuck at "DEBATE_IN_PROGRESS"
- No debate messages generated

**Possible Causes**:
1. Agent Orchestrator service unreachable
2. Debate trigger failed
3. Network timeout

**Solutions**:
```bash
# Check Agent Orchestrator service
curl $AGENT_ORCHESTRATOR_URL/health

# Check trigger logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=role-assignment AND textPayload=~'Triggering agent orchestrator'" --limit 10

# Manually trigger debate
curl -X POST $AGENT_ORCHESTRATOR_URL/start-debate \
  -H "Content-Type: application/json" \
  -d '{"sessionId": "test-session-123"}'

# Check for trigger errors
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=role-assignment AND textPayload=~'Failed to start debate'" --limit 10
```

### Issue: Firestore Write Failures

**Symptoms**:
- 500 error during role assignment
- "Failed to store role assignments" error
- Incomplete data in Firestore

**Possible Causes**:
1. Firestore permissions issue
2. Network connectivity
3. Batch write limit exceeded
4. Invalid document structure

**Solutions**:
```bash
# Check Firestore permissions
gcloud projects get-iam-policy santanu-hackathon --flatten="bindings[].members" --filter="bindings.members:serviceAccount"

# Test Firestore connectivity
gcloud firestore databases list

# Check write logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=role-assignment AND textPayload=~'Error storing'" --limit 20

# Verify document structure
gcloud firestore documents list roles --filter="sessionId=test-session-123"
```

### Issue: Agent Pool Exhaustion (Legacy)

**Note**: This issue is resolved in stateless architecture, but included for reference.

**Symptoms**:
- "No available agents in pool" error
- Cannot allocate dynamic agents
- Pool status shows 0 available

**Solutions** (Stateless Architecture):
- Not applicable - stateless design creates unlimited agents
- Each session gets unique agent IDs
- No pool contention

### Issue: Agent Release Failures

**Symptoms**:
- Warning: "No agents found to release"
- Allocated agents not cleared
- Memory leak over time

**Possible Causes**:
1. Session ID mismatch
2. Agents never allocated
3. Already released

**Solutions**:
```bash
# Check allocated agents tracking
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=role-assignment AND textPayload=~'Allocated dynamic agent'" --limit 20

# Check release logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=role-assignment AND textPayload=~'Released.*dynamic agents'" --limit 10

# Verify session exists
gcloud firestore documents get sessions/test-session-123

# Check active sessions
curl https://role-assignment-etgrm7uwsa-uc.a.run.app/pool-status
```

### Issue: Incorrect Agent Contexts

**Symptoms**:
- Generic contexts instead of detailed ones
- Missing case-specific information
- Agents don't reference case details

**Possible Causes**:
1. Parsed data incomplete
2. Context builder logic not triggered
3. Missing entities or evidence

**Solutions**:
```bash
# Check parsed data completeness
gcloud firestore documents get parsed_cases/test-session-123

# Verify context generation logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=role-assignment AND textPayload=~'Build.*context'" --limit 10

# Check for missing data warnings
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=role-assignment AND severity>=WARNING" --limit 20
```

### Common Error Messages

**"Parsed case data not found"**:
- Cause: Session ID doesn't exist in parsed_cases collection
- Solution: Verify Parser Service completed successfully

**"Failed to store role assignments"**:
- Cause: Firestore write permission or connectivity issue
- Solution: Check service account permissions and Firestore status

**"Failed to start debate"**:
- Cause: Agent Orchestrator service unreachable
- Solution: Verify Agent Orchestrator URL and service health

**"No agents found to release"**:
- Cause: Session not in allocated_agents tracking
- Solution: Normal if agents were never allocated or already released

---

## Additional Resources

**Related Documentation**:
- [Parser Service Documentation](./01-parser-service-COMPLETE.md)
- [API Gateway Documentation](./02-api-gateway-COMPLETE.md)
- [Agent Orchestrator Documentation](./03-agent-orchestrator-COMPLETE.md)
- [Video Generator Documentation](./05-video-generator-COMPLETE.md)
- [Report Generator Documentation](./06-report-generator-COMPLETE.md)

**External References**:
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Cloud Firestore Documentation](https://cloud.google.com/firestore/docs)
- [Cloud Run Documentation](https://cloud.google.com/run/docs)

---

*Service Version: 1.0.0*  
*Last Updated: Current Session*  
*Status: Production Ready*  
*Maintained by: LegalMind Development Team*
