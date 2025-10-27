# API and WebSocket Integration - Detailed Documentation

## Table of Contents
1. [API Client Overview](#api-client-overview)
2. [HTTP Endpoints](#http-endpoints)
3. [WebSocket Client](#websocket-client)
4. [Error Handling](#error-handling)
5. [Polling Strategies](#polling-strategies)
6. [Type Definitions](#type-definitions)

---

## API Client Overview

**File**: `src/lib/api.ts`

The API client uses Axios for HTTP communication with the backend API Gateway. It provides a centralized interface for all API calls with consistent error handling and timeout configuration.

### Configuration

```typescript
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_URL,
  timeout: 90000, // 90 seconds (accounts for parsing + role assignment)
  headers: {
    'Content-Type': 'application/json',
  },
});
```

### Error Handling

```typescript
const handleApiError = (error: unknown): never => {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<{ detail?: string; message?: string }>;
    const message = axiosError.response?.data?.detail || 
                   axiosError.response?.data?.message || 
                   axiosError.message || 
                   'An unexpected error occurred';
    throw new Error(message);
  }
  throw error;
};
```

---

## HTTP Endpoints

### 1. Upload Case Document

**Function**: `uploadCaseDocument(file: File): Promise<UploadResponse>`

**HTTP Method**: `POST`  
**Endpoint**: `/api/upload`  
**Content-Type**: `multipart/form-data`

**Purpose**: Upload a legal case document (PDF, DOC, DOCX) to initiate a courtroom simulation.

**Request**:
```typescript
const formData = new FormData();
formData.append('file', file);

const response = await apiClient.post<UploadResponse>('/api/upload', formData, {
  headers: {
    'Content-Type': 'multipart/form-data',
  },
});
```

**Response**:
```typescript
interface UploadResponse {
  sessionId: string;
  message: string;
  status: string;
}

// Example
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Document uploaded successfully",
  "status": "CREATED"
}
```

**Error Responses**:
- `400 Bad Request`: Invalid file type or size
- `413 Payload Too Large`: File exceeds 10MB limit
- `500 Internal Server Error`: Server processing error

**Usage Example**:
```typescript
try {
  const response = await uploadCaseDocument(file);
  console.log('Session ID:', response.sessionId);
  router.push(`/chat/${response.sessionId}`);
} catch (error) {
  console.error('Upload failed:', error.message);
}
```

---

### 2. Get Session Status

**Function**: `getSessionStatus(sessionId: string): Promise<StatusResponse>`

**HTTP Method**: `GET`  
**Endpoint**: `/api/status/{sessionId}`

**Purpose**: Retrieve the current status of a courtroom simulation session.

**Request**:
```typescript
const response = await apiClient.get<StatusResponse>(`/api/status/${sessionId}`);
```

**Response**:
```typescript
interface StatusResponse {
  sessionId: string;
  status: 'CREATED' | 'PARSING' | 'ROLE_ASSIGNMENT' | 'DEBATE_IN_PROGRESS' | 
          'VERDICT_ANNOUNCED' | 'GENERATING_OUTPUTS' | 'COMPLETED' | 'ERROR';
  message?: string;
  currentStage?: string;
  progress?: number;
}

// Example
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "status": "DEBATE_IN_PROGRESS",
  "currentStage": "examination",
  "progress": 45
}
```

**Status Flow**:
```
CREATED → PARSING → ROLE_ASSIGNMENT → DEBATE_IN_PROGRESS → 
VERDICT_ANNOUNCED → GENERATING_OUTPUTS → COMPLETED
```

**Usage Example**:
```typescript
const status = await getSessionStatus(sessionId);
if (status.status === 'DEBATE_IN_PROGRESS') {
  router.push(`/chat/${sessionId}`);
} else if (status.status === 'COMPLETED') {
  router.push(`/results/${sessionId}`);
}
```

---

### 3. Get Results

**Function**: `getResults(sessionId: string): Promise<ResultsResponse>`

**HTTP Method**: `GET`  
**Endpoint**: `/api/results/{sessionId}`

**Purpose**: Retrieve URLs for generated video and PDF report.

**Request**:
```typescript
const response = await apiClient.get<ResultsResponse>(`/api/results/${sessionId}`);
```

**Response**:
```typescript
interface ResultsResponse {
  sessionId: string;
  videoUrl: string | null;
  pdfUrl: string | null;
  videoStatus: 'generating' | 'ready' | 'error';
  pdfStatus: 'generating' | 'ready' | 'error';
  videoProgress?: number;
  pdfProgress?: number;
}

// Example
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "videoUrl": "https://storage.googleapis.com/legalmind-videos/550e8400.mp4",
  "pdfUrl": "https://storage.googleapis.com/legalmind-reports/550e8400.pdf",
  "videoStatus": "ready",
  "pdfStatus": "ready"
}
```

**Usage Example**:
```typescript
const results = await getResults(sessionId);
if (results.videoStatus === 'ready' && results.videoUrl) {
  // Display video player
}
if (results.pdfStatus === 'ready' && results.pdfUrl) {
  // Display PDF viewer
}
```

---

### 4. Trigger Outputs

**Function**: `triggerOutputs(sessionId: string): Promise<void>`

**HTTP Method**: `POST`  
**Endpoint**: `/api/trigger-outputs/{sessionId}`

**Purpose**: Manually trigger video and PDF generation (usually automatic after verdict).

**Request**:
```typescript
await apiClient.post(`/api/trigger-outputs/${sessionId}`);
```

**Response**:
```typescript
{
  "message": "Output generation triggered",
  "sessionId": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Error Handling**:
```typescript
try {
  await triggerOutputs(sessionId);
} catch (error) {
  // Ignore if already triggered (400 status)
  if (axios.isAxiosError(error) && error.response?.status === 400) {
    console.log('Outputs already triggered');
    return;
  }
  throw error;
}
```

---

## WebSocket Client

**File**: `src/lib/websocket-native.ts`

The WebSocket client provides real-time communication with the Agent Orchestrator for live courtroom debate streaming.

### Class: CourtroomWebSocket

```typescript
class CourtroomWebSocket {
  private ws: WebSocket | null = null;
  private sessionId: string;
  private onMessageCallback: ((message: CourtMessage) => void) | null = null;
  private onStatusCallback: ((status: string) => void) | null = null;
  private onErrorCallback: ((error: string) => void) | null = null;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectTimeout: NodeJS.Timeout | null = null;

  constructor(sessionId: string) {
    this.sessionId = sessionId;
  }
}
```

### Connection

**URL Format**: `ws://localhost:8003/courtroom/{sessionId}`

```typescript
connect() {
  const wsUrl = `${WS_BASE_URL}/courtroom/${this.sessionId}`;
  this.ws = new WebSocket(wsUrl);

  this.ws.onopen = () => {
    console.log('WebSocket connected');
    this.reconnectAttempts = 0;
  };

  this.ws.onmessage = (event) => {
    const data: WSMessage = JSON.parse(event.data);
    this.handleMessage(data);
  };

  this.ws.onerror = (error) => {
    console.error('WebSocket error:', error);
  };

  this.ws.onclose = (event) => {
    console.log('WebSocket disconnected');
    // Auto-reconnect logic
  };
}
```

### Message Types

```typescript
interface WSMessage {
  type: 'agent_message' | 'status_update' | 'error' | 'connection_established';
  message?: CourtMessage;
  status?: string;
  error?: string;
}
```

**1. Agent Message**
```json
{
  "type": "agent_message",
  "message": {
    "id": "msg-123",
    "sessionId": "550e8400-e29b-41d4-a716-446655440000",
    "agentId": "agent-prosecutor-1",
    "agentName": "District Attorney Sarah Chen",
    "agentRole": "prosecutor",
    "content": "Your Honor, the evidence clearly shows...",
    "tone": "confident",
    "emotion": "determined",
    "stage": "opening",
    "timestamp": "2025-01-27T10:30:00Z",
    "legalCitations": [
      {
        "jurisdiction": "IPC",
        "section": "302",
        "description": "Punishment for murder"
      }
    ]
  }
}
```

**2. Status Update**
```json
{
  "type": "status_update",
  "status": "VERDICT_ANNOUNCED"
}
```

**3. Error**
```json
{
  "type": "error",
  "error": "Connection lost. Attempting to reconnect..."
}
```

### Event Handlers

```typescript
// Register message handler
ws.onMessage((message: CourtMessage) => {
  console.log('New message:', message);
  setMessages(prev => [...prev, message]);
});

// Register status handler
ws.onStatus((status: string) => {
  console.log('Status update:', status);
  setCurrentStage(status);
});

// Register error handler
ws.onError((error: string) => {
  console.error('WebSocket error:', error);
  setError(error);
});
```

### Reconnection Logic

```typescript
ws.onclose = (event) => {
  if (event.code !== 1000 && this.reconnectAttempts < this.maxReconnectAttempts) {
    const delay = Math.min(1000 * Math.pow(2, this.reconnectAttempts), 5000);
    console.log(`Reconnecting in ${delay}ms...`);
    
    this.reconnectTimeout = setTimeout(() => {
      this.reconnectAttempts++;
      this.connect();
    }, delay);
  }
};
```

**Reconnection Strategy**:
- Exponential backoff: 1s, 2s, 4s, 5s, 5s
- Maximum 5 attempts
- Automatic cleanup on success

### Disconnection

```typescript
disconnect() {
  if (this.reconnectTimeout) {
    clearTimeout(this.reconnectTimeout);
  }

  if (this.ws) {
    this.ws.close(1000, 'Client disconnecting');
    this.ws = null;
  }
}
```

### Usage Example

```typescript
useEffect(() => {
  const ws = new CourtroomWebSocket(sessionId);

  ws.onMessage((message) => {
    setChatState(prev => ({
      ...prev,
      messages: [...prev.messages, message],
    }));
  });

  ws.onStatus((status) => {
    if (status === 'VERDICT_ANNOUNCED') {
      router.push(`/results/${sessionId}`);
    }
  });

  ws.onError((error) => {
    setError(error);
  });

  ws.connect();

  return () => {
    ws.disconnect();
  };
}, [sessionId]);
```

---

## Error Handling

### API Errors

```typescript
try {
  const response = await uploadCaseDocument(file);
} catch (error) {
  if (error.message.includes('413')) {
    setError('File too large. Maximum size is 10MB.');
  } else if (error.message.includes('400')) {
    setError('Invalid file type. Please upload PDF, DOC, or DOCX.');
  } else if (error.message.includes('timeout')) {
    setError('Request timed out. Please try again.');
  } else {
    setError('Upload failed. Please try again.');
  }
}
```

### WebSocket Errors

```typescript
ws.onError((error) => {
  if (reconnectAttempts >= maxReconnectAttempts) {
    setError('Failed to connect to courtroom. Please refresh the page.');
  } else {
    setError('Connection interrupted. Reconnecting...');
  }
});
```

---

## Polling Strategies

### Status Polling

**Function**: `pollStatus(sessionId, onUpdate, interval)`

**Purpose**: Poll session status until debate starts or error occurs.

```typescript
export const pollStatus = (
  sessionId: string,
  onUpdate: (status: StatusResponse) => void,
  interval: number = 2000
): (() => void) => {
  const intervalId = setInterval(async () => {
    try {
      const status = await getSessionStatus(sessionId);
      onUpdate(status);
      
      // Stop polling if completed or error
      if (status.status === 'COMPLETED' || status.status === 'ERROR') {
        clearInterval(intervalId);
      }
    } catch (error) {
      console.error('Error polling status:', error);
    }
  }, interval);

  // Return cleanup function
  return () => clearInterval(intervalId);
};
```

**Usage**:
```typescript
const cleanup = pollStatus(sessionId, (status) => {
  if (status.status === 'DEBATE_IN_PROGRESS') {
    cleanup();
    router.push(`/chat/${sessionId}`);
  }
});
```

### Results Polling

**Function**: `pollResults(sessionId, onUpdate, interval)`

**Purpose**: Poll results until video and PDF are ready.

```typescript
export const pollResults = (
  sessionId: string,
  onUpdate: (results: ResultsResponse) => void,
  interval: number = 5000
): (() => void) => {
  const intervalId = setInterval(async () => {
    try {
      const results = await getResults(sessionId);
      onUpdate(results);
      
      // Stop polling if both are ready or errored
      if ((results.videoStatus === 'ready' || results.videoStatus === 'error') &&
          (results.pdfStatus === 'ready' || results.pdfStatus === 'error')) {
        clearInterval(intervalId);
      }
    } catch (error) {
      console.error('Error polling results:', error);
    }
  }, interval);

  return () => clearInterval(intervalId);
};
```

**Usage**:
```typescript
const cleanup = pollResults(sessionId, (results) => {
  setResultsState(results);
});

// Cleanup on unmount
return () => cleanup();
```

---

## Type Definitions

### API Types

```typescript
// Upload response
interface UploadResponse {
  sessionId: string;
  message: string;
  status: string;
}

// Status response
interface StatusResponse {
  sessionId: string;
  status: 'CREATED' | 'PARSING' | 'ROLE_ASSIGNMENT' | 'DEBATE_IN_PROGRESS' | 
          'VERDICT_ANNOUNCED' | 'GENERATING_OUTPUTS' | 'COMPLETED' | 'ERROR';
  message?: string;
  currentStage?: string;
  progress?: number;
}

// Results response
interface ResultsResponse {
  sessionId: string;
  videoUrl: string | null;
  pdfUrl: string | null;
  videoStatus: 'generating' | 'ready' | 'error';
  pdfStatus: 'generating' | 'ready' | 'error';
  videoProgress?: number;
  pdfProgress?: number;
}
```

### WebSocket Types

```typescript
// WebSocket message
interface WSMessage {
  type: 'agent_message' | 'status_update' | 'error' | 'connection_established';
  message?: CourtMessage;
  status?: string;
  error?: string;
}

// Court message
interface CourtMessage {
  id: string;
  sessionId: string;
  agentId: string;
  agentName: string;
  agentRole: string;
  content: string;
  tone: string;
  emotion: string;
  stage: string;
  timestamp: string;
  legalCitations?: LegalCitation[];
  references?: string[];
}

// Legal citation
interface LegalCitation {
  jurisdiction: string;
  section: string;
  description: string;
}
```

---

## Best Practices

### 1. Always Handle Errors
```typescript
try {
  const response = await apiCall();
} catch (error) {
  // Show user-friendly error message
  setError(getUserFriendlyMessage(error));
}
```

### 2. Clean Up Resources
```typescript
useEffect(() => {
  const cleanup = pollStatus(sessionId, onUpdate);
  return () => cleanup(); // Always cleanup
}, [sessionId]);
```

### 3. Use Timeouts
```typescript
const apiClient = axios.create({
  timeout: 90000, // Prevent hanging requests
});
```

### 4. Implement Retry Logic
```typescript
const maxRetries = 3;
for (let i = 0; i < maxRetries; i++) {
  try {
    return await apiCall();
  } catch (error) {
    if (i === maxRetries - 1) throw error;
    await delay(1000 * (i + 1));
  }
}
```

### 5. Validate Before Sending
```typescript
const validation = validateFile(file);
if (!validation.valid) {
  setError(validation.error);
  return;
}
await uploadCaseDocument(file);
```

---

**Last Updated**: 2025-01-27  
**Version**: 1.0.0
