# API Gateway - Complete Documentation

## Table of Contents
1. [Overview](#overview)
2. [Service Information](#service-information)
3. [Objective](#objective)
4. [High-Level Architecture](#high-level-architecture)
5. [Detailed Workflow](#detailed-workflow)
6. [API Endpoints](#api-endpoints)
7. [Authentication & Authorization](#authentication--authorization)
8. [Rate Limiting](#rate-limiting)
9. [Request/Response Flow](#requestresponse-flow)
10. [Error Handling](#error-handling)
11. [Performance Metrics](#performance-metrics)
12. [Configuration](#configuration)
13. [Testing](#testing)
14. [Deployment](#deployment)
15. [Troubleshooting](#troubleshooting)

---

## Overview

The API Gateway is the single entry point for all frontend-to-backend communication in the LegalMind system. It handles document uploads, session management, status tracking, and result retrieval while providing authentication, rate limiting, and request routing to downstream microservices.

**Key Responsibilities:**
- Document upload and validation
- Session creation and tracking
- Request routing to microservices
- Authentication and authorization (JWT-ready)
- Rate limiting and quota management
- CORS handling for cross-origin requests
- Error handling and logging

---

## Service Information

| Property | Value |
|----------|-------|
| **Service Name** | API Gateway |
| **URL (Production)** | https://api-gateway-201655262895.us-central1.run.app |
| **Port** | 8000 |
| **Framework** | FastAPI (Python) |
| **Avg Response Time** | <1 second (excluding async operations) |
| **Max File Size** | 10 MB |
| **Supported Formats** | PDF, DOC, DOCX |
| **Version** | 1.0.0 |

---

## Objective

Serve as the unified interface between frontend and backend:

1. **Document Management**: Handle file uploads to Cloud Storage
2. **Session Management**: Create and track case processing sessions
3. **Request Routing**: Forward requests to appropriate microservices
4. **Access Control**: Authenticate users and enforce rate limits
5. **Status Tracking**: Provide real-time session status updates
6. **Result Delivery**: Return video and PDF URLs when ready

---

## High-Level Architecture

### System Context Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        FE[Next.js Frontend<br/>React Application]
    end
    
    subgraph "API Gateway"
        direction TB
        API[FastAPI Server<br/>Port 8000]
        
        subgraph "Middleware"
            CORS[CORS Handler]
            AUTH[JWT Auth<br/>Optional]
            RATE[Rate Limiter]
        end
        
        subgraph "Core Functions"
            UP[Upload Handler]
            STAT[Status Tracker]
            RES[Results Handler]
            TRIG[Output Trigger]
        end
    end
    
    subgraph "Backend Services"
        PS[Parser Service]
        RA[Role Assignment]
        AO[Agent Orchestrator]
        VG[Video Generator]
        RG[Report Generator]
    end
    
    subgraph "Data Layer"
        GCS[Cloud Storage<br/>Documents]
        FS[Firestore<br/>Sessions/Outputs]
    end
    
    FE -->|HTTP/REST| API
    API --> CORS
    CORS --> AUTH
    AUTH --> RATE
    RATE --> UP
    RATE --> STAT
    RATE --> RES
    RATE --> TRIG
    
    UP -->|Upload| GCS
    UP -->|Create Session| FS
    UP -->|Trigger| PS
    
    STAT -->|Query| FS
    RES -->|Query| FS
    
    TRIG -->|POST| VG
    TRIG -->|POST| RG
    
    PS -.->|Auto-chain| RA
    RA -.->|Auto-chain| AO
    AO -.->|Auto-trigger| VG
    AO -.->|Auto-trigger| RG
    
    style API fill:#4A90E2,color:#fff
    style UP fill:#50C878,color:#fff
    style RATE fill:#FF6B6B,color:#fff
```

### Request Flow Architecture

```mermaid
graph LR
    subgraph "API Gateway Components"
        A[FastAPI App]
        B[Auth Middleware]
        C[Rate Limiter]
        D[Upload Handler]
        E[Status Handler]
        F[Results Handler]
        G[Trigger Handler]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    
    D -->|Async| H[Parser Service]
    G -->|Async| I[Video Generator]
    G -->|Async| J[Report Generator]
    
    style A fill:#4A90E2
    style C fill:#FF6B6B
```

---

## Detailed Workflow

### 1. Document Upload Flow

```mermaid
sequenceDiagram
    autonumber
    participant FE as Frontend
    participant AG as API Gateway
    participant AUTH as Auth Middleware
    participant RATE as Rate Limiter
    participant GCS as Cloud Storage
    participant FS as Firestore
    participant PS as Parser Service
    
    Note over FE,PS: Phase 1: Upload Request
    FE->>AG: POST /api/upload<br/>multipart/form-data
    activate AG
    
    Note over AG,AUTH: Phase 2: Authentication
    AG->>AUTH: Extract JWT token
    AUTH->>AUTH: Decode & validate token
    alt Valid Token
        AUTH-->>AG: user_id from token
    else No Token / Invalid
        AUTH-->>AG: user_id = "anonymous"
    end
    
    Note over AG,RATE: Phase 3: Rate Limiting
    AG->>RATE: check_rate_limit(user_id, "upload")
    RATE->>RATE: Check upload count<br/>(10 per hour)
    
    alt Rate Limit Exceeded
        RATE-->>AG: 429 Too Many Requests
        AG-->>FE: Error: Rate limit exceeded
    end
    
    RATE->>RATE: Check concurrent sessions<br/>(5 max)
    alt Too Many Concurrent
        RATE-->>AG: 429 Too Many Requests
        AG-->>FE: Error: Too many sessions
    end
    
    RATE-->>AG: Rate limit OK
    
    Note over AG: Phase 4: File Validation
    AG->>AG: Validate content type<br/>(PDF, DOC, DOCX)
    
    alt Invalid Type
        AG-->>FE: 400 Bad Request<br/>"Invalid file type"
    end
    
    AG->>AG: Check file size<br/>(max 10MB)
    
    alt File Too Large
        AG-->>FE: 400 Bad Request<br/>"File too large"
    end
    
    Note over AG,GCS: Phase 5: Upload to Storage
    AG->>AG: Generate session_id (UUID)
    AG->>GCS: Upload file<br/>gs://bucket/{session_id}/{filename}
    GCS-->>AG: document_url
    
    Note over AG,FS: Phase 6: Create Session
    AG->>FS: Create session document
    Note over FS: sessions/{session_id}<br/>{<br/>  status: "CREATED",<br/>  documentUrl: "gs://...",<br/>  userId: user_id<br/>}
    
    Note over AG,PS: Phase 7: Trigger Parser (Async)
    AG->>AG: asyncio.create_task(trigger_parser())
    Note over AG: Fire and forget<br/>Don't wait for response
    
    AG->>PS: POST /parse<br/>{sessionId, documentUrl}
    Note over PS: Parser processes<br/>in background
    
    AG-->>FE: 200 OK<br/>{sessionId, status: "CREATED"}
    deactivate AG
    
    Note over FE: Frontend starts polling<br/>/api/status/{sessionId}
```

### 2. Status Polling Flow

```mermaid
sequenceDiagram
    autonumber
    participant FE as Frontend
    participant AG as API Gateway
    participant FS as Firestore
    
    loop Every 2 seconds
        FE->>AG: GET /api/status/{sessionId}
        activate AG
        AG->>FS: Get session document
        FS-->>AG: {status, currentStage}
        AG-->>FE: {sessionId, status, message}
        deactivate AG
        
        alt Status = DEBATE_IN_PROGRESS
            FE->>FE: Redirect to /chat/{sessionId}
        else Status = ERROR
            FE->>FE: Show error message
        end
    end
```

### 3. Results Retrieval Flow

```mermaid
sequenceDiagram
    autonumber
    participant FE as Frontend
    participant AG as API Gateway
    participant FS as Firestore
    
    loop Every 5 seconds
        FE->>AG: GET /api/results/{sessionId}
        activate AG
        AG->>FS: Get outputs document
        
        alt Outputs Exist
            FS-->>AG: {videoUrl, pdfUrl, videoStatus, pdfStatus}
        else No Outputs Yet
            FS-->>AG: null
            AG->>AG: Return default generating status
        end
        
        AG-->>FE: {videoUrl, pdfUrl, videoStatus, pdfStatus}
        deactivate AG
        
        alt Both Ready
            FE->>FE: Stop polling<br/>Display video & PDF
        end
    end
```

### 4. Manual Output Trigger Flow

```mermaid
sequenceDiagram
    autonumber
    participant FE as Frontend
    participant AG as API Gateway
    participant FS as Firestore
    participant VG as Video Generator
    participant RG as Report Generator
    
    FE->>AG: POST /api/trigger-outputs/{sessionId}
    activate AG
    
    AG->>FS: Get session document
    FS-->>AG: {status: "VERDICT_ANNOUNCED"}
    
    alt Session Not Complete
        AG-->>FE: 400 Bad Request<br/>"Session not complete yet"
    end
    
    AG->>FS: Get outputs document
    
    alt Already Triggered
        FS-->>AG: {videoStatus: "generating"}
        AG-->>FE: "Outputs already in progress"
    end
    
    AG->>FS: Initialize outputs document
    Note over FS: outputs/{session_id}<br/>{<br/>  videoStatus: "generating",<br/>  pdfStatus: "generating"<br/>}
    
    par Trigger Video
        AG->>VG: POST /generate-video<br/>{sessionId}
        Note over VG: Generates video<br/>in background
    and Trigger Report
        AG->>RG: POST /generate-report<br/>{sessionId}
        Note over RG: Generates PDF<br/>in background
    end
    
    AG-->>FE: 200 OK<br/>"Output generation triggered"
    deactivate AG
```

---

## API Endpoints

### 1. POST /api/upload

Upload a legal case document and create a new session.

**Request**:
```http
POST /api/upload HTTP/1.1
Content-Type: multipart/form-data
Authorization: Bearer <jwt_token>  (optional)

file: <binary_data>
```

**cURL Example**:
```bash
curl -X POST https://api-gateway-201655262895.us-central1.run.app/api/upload \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "file=@case_document.pdf"
```

**Response** (200 OK):
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "status": "CREATED",
  "message": "Document uploaded successfully"
}
```

**Error Responses**:

```json
// 400 - Invalid File Type
{
  "detail": "Invalid file type. Only PDF, DOC, and DOCX are allowed."
}

// 400 - File Too Large
{
  "detail": "File too large (max 10MB)"
}

// 429 - Rate Limit Exceeded
{
  "detail": "Rate limit exceeded. Maximum 10 uploads per hour."
}

// 429 - Too Many Concurrent Sessions
{
  "detail": "Too many concurrent sessions. Maximum 5 allowed."
}

// 500 - Server Error
{
  "detail": "Internal server error message"
}
```

**Validation Rules**:
- **File Type**: Must be PDF, DOC, or DOCX
- **File Size**: Maximum 10 MB
- **Rate Limit**: 10 uploads per hour per user
- **Concurrent Sessions**: Maximum 5 active sessions per user

---

### 2. GET /api/status/{session_id}

Get the current status of a case processing session.

**Request**:
```http
GET /api/status/550e8400-e29b-41d4-a716-446655440000 HTTP/1.1
```

**Response** (200 OK):
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "status": "DEBATE_IN_PROGRESS",
  "currentStage": "examination",
  "message": "Status: DEBATE_IN_PROGRESS"
}
```

**Status Values**:
- `CREATED`: Session created, parsing not started
- `PARSING`: Document being parsed
- `ROLE_ASSIGNMENT`: Agents being assigned
- `DEBATE_IN_PROGRESS`: Courtroom debate ongoing
- `VERDICT_ANNOUNCED`: Verdict delivered
- `GENERATING_OUTPUTS`: Video/PDF being generated
- `COMPLETED`: All processing complete
- `ERROR`: Error occurred

**Error Responses**:
```json
// 404 - Session Not Found
{
  "detail": "Session not found"
}
```

---

### 3. GET /api/results/{session_id}

Get video and PDF URLs for a completed session.

**Request**:
```http
GET /api/results/550e8400-e29b-41d4-a716-446655440000 HTTP/1.1
```

**Response** (200 OK):
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "videoUrl": "https://storage.googleapis.com/legalmind-videos/550e8400.mp4",
  "pdfUrl": "https://storage.googleapis.com/legalmind-reports/550e8400.pdf",
  "videoStatus": "ready",
  "pdfStatus": "ready"
}
```

**Status Values**:
- `generating`: Output being generated
- `uploading`: Uploading to Cloud Storage
- `processing`: Processing in progress
- `downloading`: Downloading from API
- `ready`: Available for viewing/download
- `error`: Generation failed

**Response When Not Ready**:
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "videoUrl": null,
  "pdfUrl": null,
  "videoStatus": "generating",
  "pdfStatus": "generating"
}
```

---

### 4. POST /api/trigger-outputs/{session_id}

Manually trigger video and report generation (fallback if auto-trigger fails).

**Request**:
```http
POST /api/trigger-outputs/550e8400-e29b-41d4-a716-446655440000 HTTP/1.1
```

**Response** (200 OK):
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Output generation triggered",
  "videoStatus": "generating",
  "pdfStatus": "generating"
}
```

**Error Responses**:
```json
// 404 - Session Not Found
{
  "detail": "Session not found"
}

// 400 - Session Not Complete
{
  "detail": "Session not complete yet"
}
```

**Response When Already Triggered**:
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Outputs already in progress or complete",
  "videoStatus": "ready",
  "pdfStatus": "ready"
}
```

---

### 5. GET /health

Health check endpoint for monitoring.

**Request**:
```http
GET /health HTTP/1.1
```

**Response** (200 OK):
```json
{
  "status": "healthy",
  "service": "api-gateway"
}
```

---

## Authentication & Authorization

### JWT Token Authentication

The API Gateway supports JWT-based authentication (currently optional for demo purposes).

**Token Format**:
```json
{
  "user_id": "user-123",
  "email": "user@example.com",
  "exp": 1735689600
}
```

**Implementation**:
```python
def get_user_id(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> str:
    if credentials:
        try:
            token = credentials.credentials
            payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
            return payload.get('user_id', 'anonymous')
        except jwt.InvalidTokenError:
            logger.warning("Invalid JWT token")
    
    # For demo purposes, allow anonymous access
    return 'anonymous'
```

**Usage**:
```bash
# With authentication
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  https://api-gateway-201655262895.us-central1.run.app/api/upload \
  -F "file=@document.pdf"

# Without authentication (demo mode)
curl https://api-gateway-201655262895.us-central1.run.app/api/upload \
  -F "file=@document.pdf"
```

**Future Enhancement**:
- Enable required authentication in production
- Implement user registration and login
- Add role-based access control (RBAC)
- Support OAuth2/OpenID Connect

---

## Rate Limiting

### Upload Rate Limit

**Limit**: 10 uploads per hour per user

**Implementation**:
```python
RATE_LIMIT_UPLOADS_PER_HOUR = 10

async def check_rate_limit(user_id: str, limit_type: str = 'upload'):
    now = datetime.utcnow()
    key = f"{user_id}_{limit_type}"
    
    if key not in rate_limit_store:
        rate_limit_store[key] = {
            'count': 0,
            'reset_time': now + timedelta(hours=1)
        }
    
    limit_data = rate_limit_store[key]
    
    # Reset if time window passed
    if now > limit_data['reset_time']:
        limit_data['count'] = 0
        limit_data['reset_time'] = now + timedelta(hours=1)
    
    # Check limit
    if limit_data['count'] >= RATE_LIMIT_UPLOADS_PER_HOUR:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    
    limit_data['count'] += 1
```

### Concurrent Session Limit

**Limit**: 5 active sessions per user

**Implementation**:
```python
RATE_LIMIT_CONCURRENT_SESSIONS = 5

# Query active sessions
active_sessions = db.collection('sessions')\
    .where('userId', '==', user_id)\
    .where('status', 'in', ['PARSING', 'ROLE_ASSIGNMENT', 'DEBATE_IN_PROGRESS'])\
    .stream()

active_count = len(list(active_sessions))

if active_count >= RATE_LIMIT_CONCURRENT_SESSIONS:
    raise HTTPException(status_code=429, detail="Too many concurrent sessions")
```

### Rate Limit Headers (Future)

```http
HTTP/1.1 200 OK
X-RateLimit-Limit: 10
X-RateLimit-Remaining: 7
X-RateLimit-Reset: 1735689600
```

---

## Request/Response Flow

### Async Task Pattern

The API Gateway uses "fire and forget" pattern for long-running operations:

```python
# Don't wait for parser to complete
async def trigger_parser():
    try:
        async with httpx.AsyncClient() as client:
            await client.post(
                f"{PARSER_URL}/parse",
                json={'sessionId': session_id, 'documentUrl': document_url},
                timeout=120.0
            )
    except Exception as e:
        logger.error(f"Failed to trigger parser: {e}")

# Fire and forget
asyncio.create_task(trigger_parser())

# Return immediately to frontend
return {"sessionId": session_id, "status": "CREATED"}
```

**Benefits**:
- Fast response times (<1s)
- Non-blocking operations
- Better user experience
- Scalable architecture

---

## Error Handling

### HTTP Status Codes

| Code | Meaning | When Used |
|------|---------|-----------|
| 200 | OK | Successful request |
| 400 | Bad Request | Invalid file type/size, session not complete |
| 404 | Not Found | Session not found |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Unexpected server error |

### Error Response Format

```json
{
  "detail": "Human-readable error message"
}
```

### Error Logging

```python
try:
    # Operation
    pass
except HTTPException:
    raise  # Re-raise HTTP exceptions
except Exception as e:
    logger.error(f"Upload error: {e}", exc_info=True)
    raise HTTPException(status_code=500, detail=str(e))
```

---

## Performance Metrics

| Metric | Value | Notes |
|--------|-------|-------|
| **Avg Response Time** | <1s | Excluding async operations |
| **Upload Endpoint** | <2s | Including GCS upload |
| **Status Endpoint** | <100ms | Firestore query |
| **Results Endpoint** | <100ms | Firestore query |
| **Trigger Endpoint** | <500ms | Fire and forget |
| **Max File Size** | 10 MB | Enforced |
| **Concurrent Requests** | 100+ | Cloud Run auto-scaling |
| **Uptime** | 99.9%+ | Cloud Run SLA |

---

## Configuration

### Environment Variables

```bash
# Required
GCP_PROJECT_ID=santanu-hackathon
GCS_DOCUMENTS_BUCKET=legalmind-documents

# Service URLs
PARSER_SERVICE_URL=https://parser-service-etgrm7uwsa-uc.a.run.app
ROLE_ASSIGNMENT_SERVICE_URL=https://role-assignment-etgrm7uwsa-uc.a.run.app
AGENT_ORCHESTRATOR_SERVICE_URL=https://agent-orchestrator-etgrm7uwsa-uc.a.run.app
VIDEO_GENERATOR_SERVICE_URL=https://video-generator-201655262895.us-central1.run.app
REPORT_GENERATOR_SERVICE_URL=https://report-generator-etgrm7uwsa-uc.a.run.app

# Authentication (Optional)
JWT_SECRET=change-this-in-production
JWT_ALGORITHM=HS256

# Rate Limiting
RATE_LIMIT_UPLOADS_PER_HOUR=10
RATE_LIMIT_CONCURRENT_SESSIONS=5

# Server
PORT=8000
```

---

## Testing

### Unit Tests

```python
# Test file validation
async def test_file_validation():
    # Invalid type
    with pytest.raises(HTTPException) as exc:
        await validate_file_type("application/json")
    assert exc.value.status_code == 400
    
    # Valid type
    await validate_file_type("application/pdf")  # Should not raise

# Test rate limiting
async def test_rate_limit():
    user_id = "test-user"
    
    # First 10 uploads should succeed
    for i in range(10):
        await check_rate_limit(user_id, "upload")
    
    # 11th should fail
    with pytest.raises(HTTPException) as exc:
        await check_rate_limit(user_id, "upload")
    assert exc.value.status_code == 429
```

### Integration Tests

```python
async def test_upload_flow():
    # Upload file
    with open("test_case.pdf", "rb") as f:
        response = await client.post(
            "/api/upload",
            files={"file": ("test.pdf", f, "application/pdf")}
        )
    
    assert response.status_code == 200
    data = response.json()
    assert "sessionId" in data
    
    # Check status
    session_id = data["sessionId"]
    response = await client.get(f"/api/status/{session_id}")
    assert response.status_code == 200
```

---

## Deployment

### Docker Build

```bash
cd backend/api-gateway
docker build -t api-gateway:latest .
```

### Cloud Run Deployment

```bash
gcloud run deploy api-gateway \
  --source backend/api-gateway \
  --region us-central1 \
  --set-env-vars GCP_PROJECT_ID=santanu-hackathon,GCS_DOCUMENTS_BUCKET=legalmind-documents \
  --allow-unauthenticated \
  --memory 1Gi \
  --cpu 1 \
  --timeout 60 \
  --max-instances 10
```

### Health Check

```bash
curl https://api-gateway-201655262895.us-central1.run.app/health
```

---

## Troubleshooting

### Issue: 429 Rate Limit Errors

**Symptoms**: Users getting "Rate limit exceeded" errors

**Solutions**:
1. Increase rate limits in environment variables
2. Implement Redis for distributed rate limiting
3. Add rate limit headers to inform users
4. Implement exponential backoff on frontend

### Issue: File Upload Failures

**Symptoms**: 500 errors during upload

**Causes**:
- Cloud Storage permissions
- Network issues
- Invalid file content

**Solutions**:
```bash
# Check Cloud Storage permissions
gsutil iam get gs://legalmind-documents

# Verify bucket exists
gsutil ls gs://legalmind-documents

# Check logs
gcloud logging read "resource.labels.service_name=api-gateway" --limit 50
```

### Issue: Async Tasks Not Triggering

**Symptoms**: Parser/generators not starting

**Solutions**:
1. Check service URLs in environment variables
2. Verify network connectivity between services
3. Check Cloud Logging for HTTP errors
4. Ensure services are deployed and healthy

---

*Service Version: 1.0.0*
*Last Updated: Current Session*
*Status: Production Ready*
