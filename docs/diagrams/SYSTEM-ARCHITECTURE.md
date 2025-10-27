# LegalMind - Complete System Architecture

## Overview

This document provides comprehensive architectural diagrams for the entire LegalMind AI-Powered Courtroom Simulator system, including frontend, backend services, infrastructure, and AI models.

---

## 1. High-Level System Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        USER[👤 User<br/>Web Browser]
    end
    
    subgraph "Frontend Layer - Next.js 14"
        FE[Frontend Application<br/>Port 3000<br/>Next.js + React + TypeScript]
    end
    
    subgraph "Backend Services Layer - FastAPI"
        AG[API Gateway<br/>Port 8000<br/>HTTP REST API]
        PS[Parser Service<br/>Port 8001<br/>Document Processing]
        RA[Role Assignment<br/>Port 8002<br/>Agent Role Analysis]
        AO[Agent Orchestrator<br/>Port 8003<br/>WebSocket + Debate Management]
        VG[Video Generator<br/>Port 8004<br/>Veo 3 Integration]
        RG[Report Generator<br/>Port 8005<br/>PDF Generation]
    end
    
    subgraph "AI Models Layer - Google Cloud"
        GEMINI[Gemini 2.5 Flash<br/>Text Generation<br/>Multi-Agent Debate]
        VEO[Veo 3<br/>Video Generation<br/>Cinematic Courtroom]
        IMAGEN[Imagen 4<br/>Image Generation<br/>Character Visuals]
    end
    
    subgraph "Infrastructure Layer - Google Cloud"
        FS[(Firestore<br/>NoSQL Database<br/>Session Data)]
        PS_TOPIC[Pub/Sub Topic<br/>parsing-complete]
        RA_TOPIC[Pub/Sub Topic<br/>roles-assigned]
        VO_TOPIC[Pub/Sub Topic<br/>verdict-announced]
        CS[Cloud Storage<br/>Videos & PDFs<br/>Documents]
        BQ[(BigQuery<br/>Legal Database<br/>IPC Sections)]
    end
    
    USER -->|HTTPS| FE
    FE -->|HTTP REST| AG
    FE -->|WebSocket| AO
    
    AG --> PS
    PS --> PS_TOPIC
    PS_TOPIC --> RA
    RA --> RA_TOPIC
    RA_TOPIC --> AO
    AO --> VO_TOPIC
    VO_TOPIC --> VG
    VO_TOPIC --> RG
    
    PS --> FS
    RA --> FS
    AO --> FS
    VG --> FS
    RG --> FS
    
    PS --> CS
    VG --> CS
    RG --> CS
    
    RA --> BQ
    AO --> BQ
    
    PS --> GEMINI
    AO --> GEMINI
    VG --> VEO
    VG --> IMAGEN
    
    style USER fill:#E8F5E9
    style FE fill:#FFF3E0
    style AG fill:#E3F2FD
    style PS fill:#F3E5F5
    style RA fill:#FCE4EC
    style AO fill:#FFF9C4
    style VG fill:#E0F2F1
    style RG fill:#FBE9E7
    style GEMINI fill:#4A90E2,color:#fff
    style VEO fill:#9B59B6,color:#fff
    style IMAGEN fill:#E74C3C,color:#fff
    style FS fill:#2ECC71,color:#fff
    style CS fill:#F39C12,color:#fff
    style BQ fill:#3498DB,color:#fff
```

---

## 2. Detailed Component Architecture

```mermaid
graph TB
    subgraph "Frontend Components"
        direction TB
        HP[Home Page<br/>Landing + Upload Modal]
        UP[Upload Page<br/>Dedicated Upload]
        CP[Chat Page<br/>Real-time Debate Stream]
        RP[Results Page<br/>Video + PDF Display]
        MB[MessageBubble<br/>Agent Message Display]
        SP[StageProgress<br/>Debate Stage Indicator]
        API_CLIENT[API Client<br/>Axios HTTP]
        WS_CLIENT[WebSocket Client<br/>Native WebSocket]
    end
    
    subgraph "API Gateway Components"
        UPLOAD_EP[Upload Endpoint<br/>/api/upload]
        STATUS_EP[Status Endpoint<br/>/api/status]
        RESULTS_EP[Results Endpoint<br/>/api/results]
        TRIGGER_EP[Trigger Endpoint<br/>/api/trigger-outputs]
        CORS[CORS Middleware]
    end
    
    subgraph "Parser Service Components"
        DOC_PROC[Document Processor<br/>PDF/DOC/DOCX Parser]
        ENTITY_EXT[Entity Extractor<br/>Gemini 2.5 Flash]
        PII_RED[PII Redactor<br/>Sensitive Data Removal]
        PUBSUB_PUB[Pub/Sub Publisher<br/>parsing-complete]
    end
    
    subgraph "Role Assignment Components"
        ROLE_ANAL[Role Analyzer<br/>Gemini 2.5 Flash]
        AGENT_POOL[Agent Pool Manager<br/>Dynamic Agent Creation]
        BQ_CLIENT[BigQuery Client<br/>Legal Database Query]
        FS_CLIENT[Firestore Client<br/>Session Updates]
    end
    
    subgraph "Agent Orchestrator Components"
        WS_SERVER[WebSocket Server<br/>Real-time Streaming]
        DEBATE_MGR[Debate Manager<br/>Stage Orchestration]
        DYN_AGENT[Dynamic Agent<br/>Gemini 2.5 Flash]
        LEGAL_REF[Legal Reference Engine<br/>BigQuery Integration]
        PUBSUB_SUB[Pub/Sub Subscriber<br/>roles-assigned]
    end
    
    subgraph "Video Generator Components"
        VEO_CLIENT[Veo 3 Client<br/>Async Video Generation]
        IMAGEN_CLIENT[Imagen 4 Client<br/>Character Images]
        SCRIPT_GEN[Script Generator<br/>Dialogue Processing]
        STORAGE_UP[Storage Uploader<br/>Cloud Storage]
    end
    
    subgraph "Report Generator Components"
        DATA_COLL[Data Collector<br/>Firestore Query]
        PDF_GEN[PDF Generator<br/>ReportLab]
        STYLE_MGR[Style Manager<br/>Judicial Theme]
        CONTENT_BUILD[Content Builders<br/>Cover, Summary, Transcript]
    end
    
    HP --> API_CLIENT
    UP --> API_CLIENT
    CP --> WS_CLIENT
    CP --> MB
    CP --> SP
    RP --> API_CLIENT
    
    API_CLIENT --> UPLOAD_EP
    API_CLIENT --> STATUS_EP
    API_CLIENT --> RESULTS_EP
    API_CLIENT --> TRIGGER_EP
    WS_CLIENT --> WS_SERVER
    
    UPLOAD_EP --> DOC_PROC
    DOC_PROC --> ENTITY_EXT
    ENTITY_EXT --> PII_RED
    PII_RED --> PUBSUB_PUB
    
    PUBSUB_PUB --> ROLE_ANAL
    ROLE_ANAL --> AGENT_POOL
    AGENT_POOL --> BQ_CLIENT
    AGENT_POOL --> FS_CLIENT
    
    FS_CLIENT --> PUBSUB_SUB
    PUBSUB_SUB --> DEBATE_MGR
    DEBATE_MGR --> DYN_AGENT
    DYN_AGENT --> LEGAL_REF
    DEBATE_MGR --> WS_SERVER
    
    DEBATE_MGR --> VEO_CLIENT
    VEO_CLIENT --> IMAGEN_CLIENT
    IMAGEN_CLIENT --> SCRIPT_GEN
    SCRIPT_GEN --> STORAGE_UP
    
    DEBATE_MGR --> DATA_COLL
    DATA_COLL --> PDF_GEN
    PDF_GEN --> STYLE_MGR
    STYLE_MGR --> CONTENT_BUILD
    CONTENT_BUILD --> STORAGE_UP
    
    style HP fill:#E8F5E9
    style CP fill:#FCE4EC
    style RP fill:#E3F2FD
    style DEBATE_MGR fill:#FFF9C4
    style DYN_AGENT fill:#4A90E2,color:#fff
    style VEO_CLIENT fill:#9B59B6,color:#fff
    style PDF_GEN fill:#E74C3C,color:#fff
```

---

## 3. Infrastructure Architecture

```mermaid
graph TB
    subgraph "Google Cloud Platform"
        direction TB
        
        subgraph "Compute - Cloud Run"
            CR_FE[Frontend<br/>Next.js Container<br/>Auto-scaling]
            CR_AG[API Gateway<br/>FastAPI Container<br/>Auto-scaling]
            CR_PS[Parser Service<br/>FastAPI Container<br/>Auto-scaling]
            CR_RA[Role Assignment<br/>FastAPI Container<br/>Auto-scaling]
            CR_AO[Agent Orchestrator<br/>FastAPI Container<br/>Auto-scaling]
            CR_VG[Video Generator<br/>FastAPI Container<br/>Auto-scaling]
            CR_RG[Report Generator<br/>FastAPI Container<br/>Auto-scaling]
        end
        
        subgraph "Storage"
            FS_DB[(Firestore<br/>Session Data<br/>Messages<br/>Agent States)]
            BQ_DB[(BigQuery<br/>Legal Database<br/>IPC Sections<br/>Case Laws)]
            CS_BUCKET[Cloud Storage<br/>Buckets:<br/>- Documents<br/>- Videos<br/>- PDFs]
        end
        
        subgraph "Messaging"
            PS_TOPIC_INF[Pub/Sub Topic<br/>parsing-complete<br/>Message Queue]
            RA_TOPIC_INF[Pub/Sub Topic<br/>roles-assigned<br/>Message Queue]
            VO_TOPIC_INF[Pub/Sub Topic<br/>verdict-announced<br/>Message Queue]
        end
        
        subgraph "AI Services"
            VERTEX_AI[Vertex AI<br/>- Gemini 2.5 Flash<br/>- Veo 3<br/>- Imagen 4]
        end
        
        subgraph "Networking"
            LB[Load Balancer<br/>HTTPS/WSS<br/>SSL Termination]
            CDN[Cloud CDN<br/>Static Assets<br/>Video Streaming]
        end
        
        subgraph "Security"
            IAM[IAM<br/>Service Accounts<br/>Permissions]
            SECRET_MGR[Secret Manager<br/>API Keys<br/>Credentials]
        end
        
        subgraph "Monitoring"
            LOGGING[Cloud Logging<br/>Centralized Logs]
            MONITORING[Cloud Monitoring<br/>Metrics & Alerts]
            ERROR_REP[Error Reporting<br/>Exception Tracking]
        end
    end
    
    LB --> CR_FE
    LB --> CR_AG
    LB --> CR_AO
    
    CR_AG --> CR_PS
    CR_PS --> PS_TOPIC_INF
    PS_TOPIC_INF --> CR_RA
    CR_RA --> RA_TOPIC_INF
    RA_TOPIC_INF --> CR_AO
    CR_AO --> VO_TOPIC_INF
    VO_TOPIC_INF --> CR_VG
    VO_TOPIC_INF --> CR_RG
    
    CR_PS --> FS_DB
    CR_RA --> FS_DB
    CR_AO --> FS_DB
    CR_VG --> FS_DB
    CR_RG --> FS_DB
    
    CR_RA --> BQ_DB
    CR_AO --> BQ_DB
    
    CR_PS --> CS_BUCKET
    CR_VG --> CS_BUCKET
    CR_RG --> CS_BUCKET
    
    CR_PS --> VERTEX_AI
    CR_RA --> VERTEX_AI
    CR_AO --> VERTEX_AI
    CR_VG --> VERTEX_AI
    
    CDN --> CS_BUCKET
    
    IAM --> CR_FE
    IAM --> CR_AG
    IAM --> CR_PS
    IAM --> CR_RA
    IAM --> CR_AO
    IAM --> CR_VG
    IAM --> CR_RG
    
    SECRET_MGR --> CR_PS
    SECRET_MGR --> CR_RA
    SECRET_MGR --> CR_AO
    SECRET_MGR --> CR_VG
    SECRET_MGR --> CR_RG
    
    CR_FE --> LOGGING
    CR_AG --> LOGGING
    CR_PS --> LOGGING
    CR_RA --> LOGGING
    CR_AO --> LOGGING
    CR_VG --> LOGGING
    CR_RG --> LOGGING
    
    LOGGING --> MONITORING
    LOGGING --> ERROR_REP
    
    style LB fill:#4A90E2,color:#fff
    style FS_DB fill:#2ECC71,color:#fff
    style BQ_DB fill:#3498DB,color:#fff
    style CS_BUCKET fill:#F39C12,color:#fff
    style VERTEX_AI fill:#9B59B6,color:#fff
    style IAM fill:#E74C3C,color:#fff
    style MONITORING fill:#1ABC9C,color:#fff
```

---

## 4. Data Flow Architecture

```mermaid
graph LR
    subgraph "Data Sources"
        USER_DOC[User Document<br/>PDF/DOC/DOCX]
        LEGAL_DB[Legal Database<br/>BigQuery<br/>IPC Sections]
    end
    
    subgraph "Data Processing"
        PARSE[Document Parsing<br/>Text Extraction<br/>Entity Recognition]
        ROLE_ASSIGN[Role Assignment<br/>Agent Creation<br/>Legal Analysis]
        DEBATE[Debate Generation<br/>Multi-Agent<br/>Gemini 2.5]
    end
    
    subgraph "Data Storage"
        SESSION_DATA[(Session Data<br/>Firestore<br/>Real-time)]
        MESSAGE_DATA[(Messages<br/>Firestore<br/>Streaming)]
        AGENT_DATA[(Agent States<br/>Firestore<br/>Dynamic)]
    end
    
    subgraph "Data Transformation"
        VIDEO_GEN[Video Generation<br/>Veo 3<br/>Async Processing]
        PDF_GEN[PDF Generation<br/>ReportLab<br/>Judicial Theme]
    end
    
    subgraph "Data Delivery"
        VIDEO_FILE[Video File<br/>Cloud Storage<br/>MP4 720p]
        PDF_FILE[PDF File<br/>Cloud Storage<br/>Comprehensive Report]
        STREAM[WebSocket Stream<br/>Real-time<br/>Messages]
    end
    
    USER_DOC --> PARSE
    LEGAL_DB --> ROLE_ASSIGN
    
    PARSE --> SESSION_DATA
    SESSION_DATA --> ROLE_ASSIGN
    ROLE_ASSIGN --> AGENT_DATA
    AGENT_DATA --> DEBATE
    DEBATE --> MESSAGE_DATA
    MESSAGE_DATA --> STREAM
    
    MESSAGE_DATA --> VIDEO_GEN
    MESSAGE_DATA --> PDF_GEN
    
    VIDEO_GEN --> VIDEO_FILE
    PDF_GEN --> PDF_FILE
    
    VIDEO_FILE --> USER_DOC
    PDF_FILE --> USER_DOC
    STREAM --> USER_DOC
    
    style USER_DOC fill:#E8F5E9
    style PARSE fill:#FFF3E0
    style DEBATE fill:#FCE4EC
    style VIDEO_GEN fill:#E0F2F1
    style PDF_GEN fill:#FBE9E7
    style SESSION_DATA fill:#2ECC71,color:#fff
    style VIDEO_FILE fill:#9B59B6,color:#fff
    style PDF_FILE fill:#E74C3C,color:#fff
```

---

## 5. Security Architecture

```mermaid
graph TB
    subgraph "External Access"
        INTERNET[Internet<br/>Public Access]
    end
    
    subgraph "Security Layers"
        direction TB
        
        subgraph "Network Security"
            HTTPS[HTTPS/TLS 1.3<br/>SSL Certificates<br/>Encryption in Transit]
            FIREWALL[Cloud Firewall<br/>IP Whitelisting<br/>DDoS Protection]
        end
        
        subgraph "Authentication & Authorization"
            IAM_SEC[IAM Policies<br/>Service Accounts<br/>Least Privilege]
            API_KEY[API Keys<br/>Secret Manager<br/>Rotation Policy]
        end
        
        subgraph "Data Security"
            ENCRYPT[Encryption at Rest<br/>AES-256<br/>Cloud KMS]
            PII_REDACT[PII Redaction<br/>Sensitive Data<br/>Anonymization]
            BACKUP[Automated Backups<br/>Point-in-Time Recovery<br/>Disaster Recovery]
        end
        
        subgraph "Application Security"
            CORS_SEC[CORS Policy<br/>Origin Validation<br/>Header Security]
            INPUT_VAL[Input Validation<br/>File Type Check<br/>Size Limits]
            RATE_LIMIT[Rate Limiting<br/>API Throttling<br/>Abuse Prevention]
        end
        
        subgraph "Monitoring & Compliance"
            AUDIT_LOG[Audit Logging<br/>Access Logs<br/>Change Tracking]
            ALERT[Security Alerts<br/>Anomaly Detection<br/>Incident Response]
            COMPLIANCE[Compliance<br/>GDPR Ready<br/>Data Privacy]
        end
    end
    
    subgraph "Protected Resources"
        SERVICES[Backend Services<br/>Private Network<br/>No Public IP]
        DATA[Databases<br/>Firestore + BigQuery<br/>Access Control]
        STORAGE[Cloud Storage<br/>Signed URLs<br/>Time-limited Access]
    end
    
    INTERNET --> HTTPS
    HTTPS --> FIREWALL
    FIREWALL --> IAM_SEC
    IAM_SEC --> API_KEY
    
    API_KEY --> CORS_SEC
    CORS_SEC --> INPUT_VAL
    INPUT_VAL --> RATE_LIMIT
    
    RATE_LIMIT --> SERVICES
    SERVICES --> DATA
    SERVICES --> STORAGE
    
    DATA --> ENCRYPT
    ENCRYPT --> PII_REDACT
    PII_REDACT --> BACKUP
    
    SERVICES --> AUDIT_LOG
    AUDIT_LOG --> ALERT
    ALERT --> COMPLIANCE
    
    style HTTPS fill:#4A90E2,color:#fff
    style IAM_SEC fill:#E74C3C,color:#fff
    style ENCRYPT fill:#2ECC71,color:#fff
    style PII_REDACT fill:#F39C12,color:#fff
    style AUDIT_LOG fill:#9B59B6,color:#fff
    style SERVICES fill:#3498DB,color:#fff
```

---

## 6. Deployment Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        DEV_CODE[Source Code<br/>GitHub Repository<br/>Version Control]
        DEV_LOCAL[Local Development<br/>Docker Compose<br/>Hot Reload]
    end
    
    subgraph "CI/CD Pipeline"
        direction TB
        GIT_PUSH[Git Push<br/>Trigger Build]
        CLOUD_BUILD[Cloud Build<br/>Automated Build<br/>Docker Images]
        TESTS[Automated Tests<br/>Unit + Integration<br/>E2E Tests]
        SECURITY_SCAN[Security Scan<br/>Vulnerability Check<br/>Dependency Audit]
    end
    
    subgraph "Container Registry"
        GCR[Google Container Registry<br/>Docker Images<br/>Version Tags]
    end
    
    subgraph "Staging Environment"
        STAGE_DEPLOY[Staging Deployment<br/>Cloud Run<br/>Preview URLs]
        STAGE_TEST[Staging Tests<br/>Manual QA<br/>Performance Tests]
    end
    
    subgraph "Production Environment"
        direction TB
        PROD_DEPLOY[Production Deployment<br/>Cloud Run<br/>Blue-Green Deploy]
        PROD_MONITOR[Production Monitoring<br/>Health Checks<br/>Metrics]
        PROD_ROLLBACK[Rollback Strategy<br/>Previous Version<br/>Instant Revert]
    end
    
    subgraph "Infrastructure as Code"
        TERRAFORM[Terraform<br/>Infrastructure Config<br/>State Management]
        SCRIPTS[Deployment Scripts<br/>Bash Scripts<br/>Automation]
    end
    
    DEV_CODE --> GIT_PUSH
    DEV_LOCAL --> GIT_PUSH
    
    GIT_PUSH --> CLOUD_BUILD
    CLOUD_BUILD --> TESTS
    TESTS --> SECURITY_SCAN
    SECURITY_SCAN --> GCR
    
    GCR --> STAGE_DEPLOY
    STAGE_DEPLOY --> STAGE_TEST
    STAGE_TEST --> PROD_DEPLOY
    
    PROD_DEPLOY --> PROD_MONITOR
    PROD_MONITOR --> PROD_ROLLBACK
    
    TERRAFORM --> PROD_DEPLOY
    SCRIPTS --> PROD_DEPLOY
    
    style DEV_CODE fill:#E8F5E9
    style CLOUD_BUILD fill:#4A90E2,color:#fff
    style TESTS fill:#2ECC71,color:#fff
    style GCR fill:#F39C12,color:#fff
    style PROD_DEPLOY fill:#E74C3C,color:#fff
    style PROD_MONITOR fill:#9B59B6,color:#fff
```

---

## 7. Scalability Architecture

```mermaid
graph TB
    subgraph "Load Distribution"
        LB_MAIN[Global Load Balancer<br/>Multi-Region<br/>Auto-scaling]
    end
    
    subgraph "Frontend Scaling"
        FE_INST1[Frontend Instance 1<br/>Cloud Run<br/>Auto-scale]
        FE_INST2[Frontend Instance 2<br/>Cloud Run<br/>Auto-scale]
        FE_INSTN[Frontend Instance N<br/>Cloud Run<br/>Auto-scale]
        CDN_CACHE[CDN Cache<br/>Static Assets<br/>Edge Locations]
    end
    
    subgraph "Backend Scaling"
        direction TB
        AG_POOL[API Gateway Pool<br/>Min: 1, Max: 100<br/>CPU-based]
        PS_POOL[Parser Service Pool<br/>Min: 1, Max: 50<br/>Memory-based]
        RA_POOL[Role Assignment Pool<br/>Min: 1, Max: 20<br/>Request-based]
        AO_POOL[Agent Orchestrator Pool<br/>Min: 2, Max: 50<br/>Connection-based]
        VG_POOL[Video Generator Pool<br/>Min: 0, Max: 10<br/>Queue-based]
        RG_POOL[Report Generator Pool<br/>Min: 0, Max: 10<br/>Queue-based]
    end
    
    subgraph "Database Scaling"
        FS_SCALE[(Firestore<br/>Auto-scaling<br/>Multi-region Replication)]
        BQ_SCALE[(BigQuery<br/>Serverless<br/>Petabyte Scale)]
        CS_SCALE[Cloud Storage<br/>Unlimited<br/>Multi-region)]
    end
    
    subgraph "Message Queue Scaling"
        PUBSUB_SCALE[Pub/Sub<br/>Auto-scaling<br/>Millions of Messages/sec]
    end
    
    subgraph "Monitoring & Auto-scaling"
        METRICS[Cloud Monitoring<br/>CPU, Memory, Requests<br/>Custom Metrics]
        AUTO_SCALE[Auto-scaler<br/>Scale Up/Down<br/>Predictive Scaling]
    end
    
    LB_MAIN --> FE_INST1
    LB_MAIN --> FE_INST2
    LB_MAIN --> FE_INSTN
    LB_MAIN --> CDN_CACHE
    
    FE_INST1 --> AG_POOL
    FE_INST2 --> AG_POOL
    FE_INSTN --> AG_POOL
    
    AG_POOL --> PS_POOL
    PS_POOL --> PUBSUB_SCALE
    PUBSUB_SCALE --> RA_POOL
    RA_POOL --> PUBSUB_SCALE
    PUBSUB_SCALE --> AO_POOL
    AO_POOL --> PUBSUB_SCALE
    PUBSUB_SCALE --> VG_POOL
    PUBSUB_SCALE --> RG_POOL
    
    PS_POOL --> FS_SCALE
    RA_POOL --> FS_SCALE
    AO_POOL --> FS_SCALE
    VG_POOL --> FS_SCALE
    RG_POOL --> FS_SCALE
    
    RA_POOL --> BQ_SCALE
    AO_POOL --> BQ_SCALE
    
    VG_POOL --> CS_SCALE
    RG_POOL --> CS_SCALE
    
    AG_POOL --> METRICS
    PS_POOL --> METRICS
    RA_POOL --> METRICS
    AO_POOL --> METRICS
    VG_POOL --> METRICS
    RG_POOL --> METRICS
    
    METRICS --> AUTO_SCALE
    AUTO_SCALE --> AG_POOL
    AUTO_SCALE --> PS_POOL
    AUTO_SCALE --> RA_POOL
    AUTO_SCALE --> AO_POOL
    AUTO_SCALE --> VG_POOL
    AUTO_SCALE --> RG_POOL
    
    style LB_MAIN fill:#4A90E2,color:#fff
    style CDN_CACHE fill:#F39C12,color:#fff
    style FS_SCALE fill:#2ECC71,color:#fff
    style PUBSUB_SCALE fill:#9B59B6,color:#fff
    style AUTO_SCALE fill:#E74C3C,color:#fff
```

---

## Architecture Summary

### Key Characteristics

1. **Microservices Architecture**: 6 independent services with clear responsibilities
2. **Event-Driven**: Pub/Sub messaging for asynchronous communication
3. **Scalable**: Auto-scaling Cloud Run instances based on load
4. **Resilient**: Automatic retries, circuit breakers, and fallback mechanisms
5. **Secure**: Multi-layer security with encryption, IAM, and PII redaction
6. **Observable**: Comprehensive logging, monitoring, and alerting
7. **Cloud-Native**: Fully leverages Google Cloud Platform services
8. **AI-Powered**: Integration with Gemini 2.5, Veo 3, and Imagen 4

### Technology Stack

- **Frontend**: Next.js 14, React 18, TypeScript, Tailwind CSS
- **Backend**: FastAPI, Python 3.11, Pydantic
- **AI Models**: Gemini 2.5 Flash, Veo 3, Imagen 4
- **Infrastructure**: Cloud Run, Firestore, Pub/Sub, Cloud Storage, BigQuery
- **Deployment**: Docker, Cloud Build, Terraform

---

**Last Updated**: 2025-01-27  
**Version**: 1.0.0  
**Maintainer**: LegalMind Architecture Team
