# LegalMind - Complete System Workflow

## Overview

This document provides comprehensive workflow diagrams for the entire LegalMind system, showing the complete end-to-end flow from document upload to final results delivery.

---

## 1. Complete End-to-End Workflow

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant APIGateway as API Gateway
    participant Parser as Parser Service
    participant PubSub1 as Pub/Sub<br/>parsing-complete
    participant RoleAssign as Role Assignment
    participant PubSub2 as Pub/Sub<br/>roles-assigned
    participant Orchestrator as Agent Orchestrator
    participant Firestore
    participant BigQuery
    participant Gemini as Gemini 2.5
    participant PubSub3 as Pub/Sub<br/>verdict-announced
    participant VideoGen as Video Generator
    participant ReportGen as Report Generator
    participant Veo3 as Veo 3
    participant Storage as Cloud Storage
    
    Note over User,Storage: Phase 1: Document Upload & Parsing (30s)
    User->>Frontend: Upload document (PDF/DOC/DOCX)
    Frontend->>Frontend: Validate file (type, size)
    Frontend->>APIGateway: POST /api/upload
    APIGateway->>Parser: Forward document
    Parser->>Parser: Extract text content
    Parser->>Gemini: Extract entities & charges
    Gemini-->>Parser: Entities, charges, evidence
    Parser->>Parser: Redact PII
    Parser->>Firestore: Store session data
    Parser->>Storage: Store original document
    Parser->>PubSub1: Publish parsing-complete
    Parser-->>APIGateway: Return sessionId
    APIGateway-->>Frontend: {sessionId, status: PARSING}
    
    Note over User,Storage: Phase 2: Role Assignment (10s)
    PubSub1->>RoleAssign: Trigger role assignment
    RoleAssign->>Firestore: Fetch session data
    RoleAssign->>BigQuery: Query legal database
    BigQuery-->>RoleAssign: Relevant IPC sections
    RoleAssign->>Gemini: Analyze case & assign roles
    Gemini-->>RoleAssign: Role assignments
    RoleAssign->>RoleAssign: Create agent pool
    RoleAssign->>Firestore: Store agent configurations
    RoleAssign->>PubSub2: Publish roles-assigned
    
    Note over User,Storage: Phase 3: Live Courtroom Debate (3-5 min)
    Frontend->>Orchestrator: WebSocket connect
    Orchestrator-->>Frontend: Connection established
    PubSub2->>Orchestrator: Trigger debate start
    Orchestrator->>Firestore: Load agents & case data
    Orchestrator->>BigQuery: Load legal references
    
    loop Debate Stages: Opening, Examination, Cross, Closing, Verdict
        Orchestrator->>Orchestrator: Determine next speaker
        Orchestrator->>Gemini: Generate agent response
        Gemini-->>Orchestrator: Agent message
        Orchestrator->>BigQuery: Fetch legal citations
        BigQuery-->>Orchestrator: IPC sections
        Orchestrator->>Firestore: Store message
        Orchestrator->>Frontend: Stream message (WebSocket)
        Frontend->>User: Display message in real-time
    end
    
    Orchestrator->>Orchestrator: Announce verdict
    Orchestrator->>Firestore: Store verdict
    Orchestrator->>Frontend: Stream verdict
    Orchestrator->>PubSub3: Publish verdict-announced
    Frontend->>User: Show "Verdict Announced"
    
    Note over User,Storage: Phase 4: Output Generation (2-3 min)
    Frontend->>Frontend: Navigate to results page
    Frontend->>APIGateway: POST /api/trigger-outputs
    
    par Video Generation (90s)
        PubSub3->>VideoGen: Trigger video generation
        VideoGen->>Firestore: Fetch all messages
        VideoGen->>VideoGen: Generate script
        VideoGen->>Veo3: Generate video (async)
        Note over Veo3: Veo 3 processes<br/>cinematic courtroom video<br/>with character emotions
        Veo3-->>VideoGen: Video URL (polling)
        VideoGen->>Storage: Upload video
        VideoGen->>Firestore: Update video status
    and Report Generation (60s)
        PubSub3->>ReportGen: Trigger report generation
        ReportGen->>Firestore: Fetch all data
        ReportGen->>ReportGen: Generate PDF (ReportLab)
        ReportGen->>Storage: Upload PDF
        ReportGen->>Firestore: Update PDF status
    end
    
    Note over User,Storage: Phase 5: Results Delivery
    loop Poll for results (every 5s)
        Frontend->>APIGateway: GET /api/results/{sessionId}
        APIGateway->>Firestore: Check output status
        Firestore-->>APIGateway: Status update
        APIGateway-->>Frontend: {videoStatus, pdfStatus}
    end
    
    Firestore-->>Frontend: Both ready
    Frontend->>Storage: Fetch video URL
    Frontend->>Storage: Fetch PDF URL
    Storage-->>Frontend: Signed URLs
    Frontend->>User: Display video & PDF
    User->>User: Watch video, read report
    User->>Frontend: Download files
```

---

## 2. Document Processing Workflow

```mermaid
flowchart TD
    START([User Uploads Document]) --> VALIDATE{Validate File}
    VALIDATE -->|Invalid| ERROR1[Show Error:<br/>Invalid file type or size]
    VALIDATE -->|Valid| UPLOAD[Upload to API Gateway]
    
    UPLOAD --> PARSE_START[Parser Service Receives]
    PARSE_START --> EXTRACT[Extract Text Content]
    
    EXTRACT --> CHECK_TYPE{Document Type?}
    CHECK_TYPE -->|PDF| PDF_PARSE[PyPDF2 Parser]
    CHECK_TYPE -->|DOC| DOC_PARSE[python-docx Parser]
    CHECK_TYPE -->|DOCX| DOCX_PARSE[python-docx Parser]
    
    PDF_PARSE --> TEXT_READY[Text Extracted]
    DOC_PARSE --> TEXT_READY
    DOCX_PARSE --> TEXT_READY
    
    TEXT_READY --> ENTITY_EXT[Entity Extraction<br/>Gemini 2.5 Flash]
    ENTITY_EXT --> ENTITIES[Extract:<br/>- Accused name<br/>- Victim name<br/>- Charges<br/>- Evidence<br/>- Witnesses]
    
    ENTITIES --> PII_CHECK{Contains PII?}
    PII_CHECK -->|Yes| REDACT[Redact Sensitive Data:<br/>- Phone numbers<br/>- Addresses<br/>- ID numbers]
    PII_CHECK -->|No| STORE_SESSION
    REDACT --> STORE_SESSION[Store in Firestore]
    
    STORE_SESSION --> STORE_DOC[Store Original in<br/>Cloud Storage]
    STORE_DOC --> PUBLISH[Publish to Pub/Sub:<br/>parsing-complete]
    PUBLISH --> RETURN[Return sessionId<br/>to Frontend]
    RETURN --> END([Parsing Complete])
    
    ERROR1 --> END
    
    style START fill:#E8F5E9
    style ENTITY_EXT fill:#4A90E2,color:#fff
    style REDACT fill:#E74C3C,color:#fff
    style PUBLISH fill:#9B59B6,color:#fff
    style END fill:#2ECC71,color:#fff
```

---

## 3. Role Assignment Workflow

```mermaid
flowchart TD
    START([Pub/Sub Trigger:<br/>parsing-complete]) --> FETCH[Fetch Session Data<br/>from Firestore]
    
    FETCH --> QUERY_BQ[Query BigQuery<br/>Legal Database]
    QUERY_BQ --> GET_LAWS[Get Relevant:<br/>- IPC Sections<br/>- Case Laws<br/>- Precedents]
    
    GET_LAWS --> ANALYZE[Analyze Case<br/>Gemini 2.5 Flash]
    ANALYZE --> DETERMINE[Determine Required Roles]
    
    DETERMINE --> ROLE_CHECK{Case Type?}
    ROLE_CHECK -->|Criminal| CRIMINAL_ROLES[Roles:<br/>- Judge<br/>- Prosecutor<br/>- Defense<br/>- Accused<br/>- Witnesses]
    ROLE_CHECK -->|Civil| CIVIL_ROLES[Roles:<br/>- Judge<br/>- Plaintiff Attorney<br/>- Defendant Attorney<br/>- Witnesses]
    ROLE_CHECK -->|Complex| COMPLEX_ROLES[Additional Roles:<br/>- Medical Expert<br/>- Investigator<br/>- Character Witness]
    
    CRIMINAL_ROLES --> CREATE_POOL[Create Agent Pool]
    CIVIL_ROLES --> CREATE_POOL
    COMPLEX_ROLES --> CREATE_POOL
    
    CREATE_POOL --> ASSIGN_ATTRS[Assign Attributes:<br/>- Name<br/>- Personality<br/>- Background<br/>- Objectives]
    
    ASSIGN_ATTRS --> STORE_AGENTS[Store Agent Configs<br/>in Firestore]
    STORE_AGENTS --> UPDATE_STATUS[Update Session Status:<br/>ROLE_ASSIGNMENT → READY]
    
    UPDATE_STATUS --> PUBLISH[Publish to Pub/Sub:<br/>roles-assigned]
    PUBLISH --> END([Role Assignment Complete])
    
    style START fill:#E8F5E9
    style ANALYZE fill:#4A90E2,color:#fff
    style CREATE_POOL fill:#F39C12,color:#fff
    style PUBLISH fill:#9B59B6,color:#fff
    style END fill:#2ECC71,color:#fff
```

---

## 4. Courtroom Debate Workflow

```mermaid
flowchart TD
    START([Pub/Sub Trigger:<br/>roles-assigned]) --> WS_CONNECT{WebSocket<br/>Connected?}
    WS_CONNECT -->|No| WAIT[Wait for Connection]
    WS_CONNECT -->|Yes| LOAD_DATA[Load:<br/>- Agents<br/>- Case Data<br/>- Legal References]
    WAIT --> WS_CONNECT
    
    LOAD_DATA --> STAGE1[Stage 1:<br/>Opening Statements]
    
    STAGE1 --> JUDGE_OPEN[Judge Opens Court]
    JUDGE_OPEN --> STREAM1[Stream to Frontend]
    STREAM1 --> PROS_OPEN[Prosecutor Opening]
    PROS_OPEN --> STREAM2[Stream to Frontend]
    STREAM2 --> DEF_OPEN[Defense Opening]
    DEF_OPEN --> STREAM3[Stream to Frontend]
    
    STREAM3 --> STAGE2[Stage 2:<br/>Witness Examination]
    
    STAGE2 --> CALL_WITNESS[Call Witness]
    CALL_WITNESS --> WITNESS_TESTIFY[Witness Testimony]
    WITNESS_TESTIFY --> STREAM4[Stream to Frontend]
    STREAM4 --> MORE_WITNESS{More Witnesses?}
    MORE_WITNESS -->|Yes| CALL_WITNESS
    MORE_WITNESS -->|No| STAGE3
    
    STAGE3[Stage 3:<br/>Cross-Examination] --> CROSS_EXAM[Defense Cross-Examines]
    CROSS_EXAM --> STREAM5[Stream to Frontend]
    STREAM5 --> PROS_REDIRECT[Prosecutor Redirect]
    PROS_REDIRECT --> STREAM6[Stream to Frontend]
    
    STREAM6 --> STAGE4[Stage 4:<br/>Closing Arguments]
    
    STAGE4 --> PROS_CLOSE[Prosecutor Closing]
    PROS_CLOSE --> STREAM7[Stream to Frontend]
    STREAM7 --> DEF_CLOSE[Defense Closing]
    DEF_CLOSE --> STREAM8[Stream to Frontend]
    
    STREAM8 --> STAGE5[Stage 5:<br/>Verdict]
    
    STAGE5 --> JUDGE_DELIBERATE[Judge Deliberates]
    JUDGE_DELIBERATE --> GEMINI_VERDICT[Gemini 2.5 Generates<br/>Verdict with Reasoning]
    GEMINI_VERDICT --> JUDGE_ANNOUNCE[Judge Announces Verdict]
    JUDGE_ANNOUNCE --> STREAM9[Stream to Frontend]
    
    STREAM9 --> STORE_VERDICT[Store Verdict in Firestore]
    STORE_VERDICT --> PUBLISH[Publish to Pub/Sub:<br/>verdict-announced]
    PUBLISH --> CLOSE_WS[Close WebSocket]
    CLOSE_WS --> END([Debate Complete])
    
    style START fill:#E8F5E9
    style STAGE1 fill:#FFF3E0
    style STAGE2 fill:#FCE4EC
    style STAGE3 fill:#E3F2FD
    style STAGE4 fill:#F3E5F5
    style STAGE5 fill:#FBE9E7
    style GEMINI_VERDICT fill:#4A90E2,color:#fff
    style PUBLISH fill:#9B59B6,color:#fff
    style END fill:#2ECC71,color:#fff
```

---

## 5. Video Generation Workflow

```mermaid
flowchart TD
    START([Pub/Sub Trigger:<br/>verdict-announced]) --> FETCH[Fetch All Messages<br/>from Firestore]
    
    FETCH --> PROCESS[Process Messages:<br/>- Extract dialogue<br/>- Identify speakers<br/>- Determine emotions]
    
    PROCESS --> SCRIPT[Generate Video Script]
    SCRIPT --> SCENES[Break into Scenes:<br/>- Opening<br/>- Examination<br/>- Verdict]
    
    SCENES --> CHAR_DESC[Generate Character<br/>Descriptions]
    CHAR_DESC --> IMAGEN[Imagen 4:<br/>Generate Character Images]
    IMAGEN --> CHAR_IMAGES[Character Visual Assets]
    
    CHAR_IMAGES --> VEO_PROMPT[Create Veo 3 Prompt:<br/>- Scene description<br/>- Character emotions<br/>- Camera angles<br/>- Dialogue]
    
    VEO_PROMPT --> VEO_SUBMIT[Submit to Veo 3<br/>Async Generation]
    VEO_SUBMIT --> VEO_PROCESS[Veo 3 Processing<br/>~60-90 seconds]
    
    VEO_PROCESS --> POLL{Check Status}
    POLL -->|Processing| WAIT[Wait 10 seconds]
    WAIT --> POLL
    POLL -->|Complete| DOWNLOAD[Download Video]
    POLL -->|Error| ERROR[Handle Error:<br/>Retry or Fallback]
    
    DOWNLOAD --> VALIDATE{Video Valid?}
    VALIDATE -->|No| ERROR
    VALIDATE -->|Yes| UPLOAD[Upload to Cloud Storage]
    
    UPLOAD --> SIGNED_URL[Generate Signed URL]
    SIGNED_URL --> UPDATE_FS[Update Firestore:<br/>videoStatus = ready<br/>videoUrl = URL]
    
    UPDATE_FS --> NOTIFY[Notify Frontend<br/>via Polling]
    NOTIFY --> END([Video Generation Complete])
    
    ERROR --> RETRY{Retry Count < 3?}
    RETRY -->|Yes| VEO_SUBMIT
    RETRY -->|No| FAIL[Mark as Failed]
    FAIL --> END
    
    style START fill:#E8F5E9
    style IMAGEN fill:#E74C3C,color:#fff
    style VEO_PROCESS fill:#9B59B6,color:#fff
    style UPLOAD fill:#F39C12,color:#fff
    style END fill:#2ECC71,color:#fff
```

---

## 6. Report Generation Workflow

```mermaid
flowchart TD
    START([Pub/Sub Trigger:<br/>verdict-announced]) --> COLLECT[Collect Data from Firestore:<br/>- Session info<br/>- All messages<br/>- Agent details<br/>- Verdict]
    
    COLLECT --> ORGANIZE[Organize Content:<br/>- Chronological order<br/>- Group by stage<br/>- Extract citations]
    
    ORGANIZE --> PDF_INIT[Initialize PDF<br/>ReportLab]
    PDF_INIT --> STYLE[Apply Judicial Theme:<br/>- Brown color scheme<br/>- Serif fonts<br/>- Professional layout]
    
    STYLE --> COVER[Build Cover Page:<br/>- Title<br/>- Session ID<br/>- Date<br/>- Case summary]
    
    COVER --> TOC[Build Table of Contents:<br/>- Section links<br/>- Page numbers]
    
    TOC --> SUMMARY[Build Executive Summary:<br/>- Case overview<br/>- Key facts<br/>- Verdict summary]
    
    SUMMARY --> TRANSCRIPT[Build Full Transcript:<br/>- All messages<br/>- Speaker labels<br/>- Timestamps<br/>- Legal citations]
    
    TRANSCRIPT --> VERDICT_SEC[Build Verdict Section:<br/>- Judge's reasoning<br/>- Legal basis<br/>- Sentence/Ruling]
    
    VERDICT_SEC --> CITATIONS[Build Citations Appendix:<br/>- All IPC sections<br/>- Case laws<br/>- References]
    
    CITATIONS --> FOOTER[Add Footer:<br/>- Page numbers<br/>- Disclaimer<br/>- Watermark]
    
    FOOTER --> GENERATE[Generate PDF File]
    GENERATE --> VALIDATE{PDF Valid?}
    
    VALIDATE -->|No| ERROR[Handle Error:<br/>Regenerate]
    VALIDATE -->|Yes| UPLOAD[Upload to Cloud Storage]
    
    UPLOAD --> SIGNED_URL[Generate Signed URL]
    SIGNED_URL --> UPDATE_FS[Update Firestore:<br/>pdfStatus = ready<br/>pdfUrl = URL]
    
    UPDATE_FS --> NOTIFY[Notify Frontend<br/>via Polling]
    NOTIFY --> END([Report Generation Complete])
    
    ERROR --> RETRY{Retry Count < 3?}
    RETRY -->|Yes| PDF_INIT
    RETRY -->|No| FAIL[Mark as Failed]
    FAIL --> END
    
    style START fill:#E8F5E9
    style STYLE fill:#8B4513,color:#fff
    style TRANSCRIPT fill:#4A90E2,color:#fff
    style UPLOAD fill:#F39C12,color:#fff
    style END fill:#2ECC71,color:#fff
```

---

## 7. Frontend User Journey Workflow

```mermaid
flowchart TD
    START([User Visits Website]) --> LANDING[Landing Page:<br/>Hero + Features]
    
    LANDING --> ACTION{User Action?}
    ACTION -->|Learn More| SCROLL[Scroll to Features]
    ACTION -->|Try It Now| MODAL[Open Upload Modal]
    SCROLL --> ACTION
    
    MODAL --> SELECT[Select/Drop File]
    SELECT --> VALIDATE{File Valid?}
    VALIDATE -->|No| ERROR1[Show Error Message]
    VALIDATE -->|Yes| UPLOAD_BTN[Click "Begin Simulation"]
    ERROR1 --> SELECT
    
    UPLOAD_BTN --> UPLOADING[Show Progress Bar]
    UPLOADING --> POLL_STATUS[Poll Status API<br/>Every 2 seconds]
    
    POLL_STATUS --> STATUS_CHECK{Status?}
    STATUS_CHECK -->|PARSING| SHOW_PARSE[Show "Analyzing document..."]
    STATUS_CHECK -->|ROLE_ASSIGNMENT| SHOW_ROLE[Show "Assigning roles..."]
    STATUS_CHECK -->|DEBATE_IN_PROGRESS| REDIRECT_CHAT
    STATUS_CHECK -->|ERROR| ERROR2[Show Error]
    
    SHOW_PARSE --> POLL_STATUS
    SHOW_ROLE --> POLL_STATUS
    ERROR2 --> LANDING
    
    REDIRECT_CHAT[Navigate to Chat Page] --> WS_CONNECT[Connect WebSocket]
    WS_CONNECT --> CHAT_READY[Chat Page Ready]
    
    CHAT_READY --> RECEIVE_MSG[Receive Message]
    RECEIVE_MSG --> DISPLAY_MSG[Display Message Bubble:<br/>- Role color<br/>- Emotion icon<br/>- Legal citations]
    
    DISPLAY_MSG --> AUTO_SCROLL[Auto-scroll to Bottom]
    AUTO_SCROLL --> TTS{TTS Enabled?}
    TTS -->|Yes| SPEAK[Speak Message]
    TTS -->|No| WAIT_NEXT
    SPEAK --> WAIT_NEXT[Wait for Next Message]
    
    WAIT_NEXT --> MORE_MSG{More Messages?}
    MORE_MSG -->|Yes| RECEIVE_MSG
    MORE_MSG -->|No| VERDICT_CHECK{Verdict Announced?}
    
    VERDICT_CHECK -->|No| WAIT_NEXT
    VERDICT_CHECK -->|Yes| SHOW_COMPLETE[Show "Verdict Announced"<br/>Button]
    
    SHOW_COMPLETE --> USER_CLICK{User Clicks?}
    USER_CLICK -->|View Results| REDIRECT_RESULTS
    USER_CLICK -->|Wait| SHOW_COMPLETE
    
    REDIRECT_RESULTS[Navigate to Results Page] --> TRIGGER[Trigger Output Generation]
    TRIGGER --> POLL_RESULTS[Poll Results API<br/>Every 5 seconds]
    
    POLL_RESULTS --> RESULTS_CHECK{Status?}
    RESULTS_CHECK -->|Generating| SHOW_PROGRESS[Show Progress Bars:<br/>- Video: X%<br/>- PDF: Y%]
    RESULTS_CHECK -->|Ready| SHOW_RESULTS
    RESULTS_CHECK -->|Error| ERROR3[Show Error]
    
    SHOW_PROGRESS --> POLL_RESULTS
    ERROR3 --> POLL_RESULTS
    
    SHOW_RESULTS[Display Results:<br/>- Video Player<br/>- PDF Viewer] --> USER_ACTION{User Action?}
    
    USER_ACTION -->|Watch Video| PLAY_VIDEO[Play Video]
    USER_ACTION -->|Read PDF| VIEW_PDF[View PDF in iframe]
    USER_ACTION -->|Download Video| DL_VIDEO[Download MP4]
    USER_ACTION -->|Download PDF| DL_PDF[Download PDF]
    USER_ACTION -->|New Simulation| LANDING
    USER_ACTION -->|View Debate| REDIRECT_CHAT
    
    PLAY_VIDEO --> USER_ACTION
    VIEW_PDF --> USER_ACTION
    DL_VIDEO --> USER_ACTION
    DL_PDF --> USER_ACTION
    
    style START fill:#E8F5E9
    style MODAL fill:#FFF3E0
    style CHAT_READY fill:#FCE4EC
    style SHOW_RESULTS fill:#E3F2FD
    style PLAY_VIDEO fill:#9B59B6,color:#fff
    style DL_PDF fill:#E74C3C,color:#fff
```

---

## 8. Error Handling & Recovery Workflow

```mermaid
flowchart TD
    START([Error Detected]) --> IDENTIFY{Error Type?}
    
    IDENTIFY -->|Upload Error| UPLOAD_ERR[Upload Error Handler]
    IDENTIFY -->|Parsing Error| PARSE_ERR[Parsing Error Handler]
    IDENTIFY -->|WebSocket Error| WS_ERR[WebSocket Error Handler]
    IDENTIFY -->|AI Model Error| AI_ERR[AI Model Error Handler]
    IDENTIFY -->|Storage Error| STORAGE_ERR[Storage Error Handler]
    
    UPLOAD_ERR --> CHECK_FILE{File Issue?}
    CHECK_FILE -->|Too Large| MSG1[Show: "File too large<br/>Max 10MB"]
    CHECK_FILE -->|Wrong Type| MSG2[Show: "Invalid file type<br/>Use PDF/DOC/DOCX"]
    CHECK_FILE -->|Network| RETRY1[Retry Upload]
    
    PARSE_ERR --> CHECK_PARSE{Parse Issue?}
    CHECK_PARSE -->|Corrupt File| MSG3[Show: "File corrupted<br/>Try another file"]
    CHECK_PARSE -->|Timeout| RETRY2[Retry Parsing]
    CHECK_PARSE -->|AI Error| AI_ERR
    
    WS_ERR --> CHECK_WS{WebSocket Issue?}
    CHECK_WS -->|Connection Lost| RECONNECT[Auto-reconnect<br/>Exponential Backoff]
    CHECK_WS -->|Max Retries| MSG4[Show: "Connection failed<br/>Refresh page"]
    CHECK_WS -->|Server Error| RETRY3[Retry Connection]
    
    AI_ERR --> CHECK_AI{AI Issue?}
    CHECK_AI -->|Rate Limit| WAIT_RETRY[Wait & Retry<br/>Exponential Backoff]
    CHECK_AI -->|Quota Exceeded| MSG5[Show: "Service busy<br/>Try again later"]
    CHECK_AI -->|Model Error| FALLBACK[Use Fallback Model]
    
    STORAGE_ERR --> CHECK_STORAGE{Storage Issue?}
    CHECK_STORAGE -->|Upload Failed| RETRY4[Retry Upload<br/>Max 3 attempts]
    CHECK_STORAGE -->|Permission| MSG6[Show: "Access denied<br/>Contact support"]
    CHECK_STORAGE -->|Not Found| MSG7[Show: "File not found<br/>Regenerate"]
    
    RECONNECT --> SUCCESS1{Connected?}
    SUCCESS1 -->|Yes| RESUME[Resume Operation]
    SUCCESS1 -->|No| CHECK_WS
    
    RETRY1 --> SUCCESS2{Success?}
    RETRY2 --> SUCCESS2
    RETRY3 --> SUCCESS2
    RETRY4 --> SUCCESS2
    WAIT_RETRY --> SUCCESS2
    
    SUCCESS2 -->|Yes| RESUME
    SUCCESS2 -->|No| LOG_ERROR[Log Error]
    
    FALLBACK --> SUCCESS3{Success?}
    SUCCESS3 -->|Yes| RESUME
    SUCCESS3 -->|No| LOG_ERROR
    
    MSG1 --> END([Error Handled])
    MSG2 --> END
    MSG3 --> END
    MSG4 --> END
    MSG5 --> END
    MSG6 --> END
    MSG7 --> END
    
    LOG_ERROR --> ALERT[Send Alert to<br/>Monitoring System]
    ALERT --> NOTIFY_USER[Notify User]
    NOTIFY_USER --> END
    
    RESUME --> END
    
    style START fill:#E74C3C,color:#fff
    style RECONNECT fill:#F39C12,color:#fff
    style FALLBACK fill:#9B59B6,color:#fff
    style RESUME fill:#2ECC71,color:#fff
    style END fill:#95A5A6
```

---

## Workflow Summary

### Key Phases

1. **Document Upload & Parsing** (30s)
   - File validation and upload
   - Text extraction
   - Entity recognition with Gemini 2.5
   - PII redaction

2. **Role Assignment** (10s)
   - Legal database query
   - Case analysis
   - Agent pool creation
   - Configuration storage

3. **Live Courtroom Debate** (3-5 min)
   - WebSocket streaming
   - Multi-agent interaction
   - Real-time message display
   - Legal citation integration

4. **Output Generation** (2-3 min)
   - Parallel video and PDF generation
   - Veo 3 cinematic video
   - ReportLab PDF report
   - Cloud Storage upload

5. **Results Delivery** (Instant)
   - Polling for completion
   - Signed URL generation
   - Video playback
   - PDF viewing and download

### Total Time: 6-10 minutes per case

---

**Last Updated**: 2025-01-27  
**Version**: 1.0.0  
**Maintainer**: LegalMind Workflow Team
