# Firestore Database Schema

## Collections

### sessions
Stores session metadata and status tracking.

**Document ID**: `{sessionId}` (UUID)

**Fields**:
```json
{
  "sessionId": "string (UUID)",
  "status": "string (enum: CREATED, PARSING, ROLE_ASSIGNMENT, DEBATE_IN_PROGRESS, VERDICT_ANNOUNCED, GENERATING_OUTPUTS, COMPLETED)",
  "createdAt": "timestamp",
  "updatedAt": "timestamp",
  "documentUrl": "string (gs:// URL)",
  "currentStage": "string (enum: opening, examination, cross, closing, verdict)",
  "jurisdiction": "string (enum: india, us)",
  "userId": "string (optional)"
}
```

**Indexes**:
- `status` (ascending)
- `createdAt` (descending)
- `userId` + `createdAt` (composite)

---

### parsed_cases
Stores extracted information from case documents.

**Document ID**: `{sessionId}`

**Fields**:
```json
{
  "sessionId": "string (UUID)",
  "entities": {
    "accused": ["string"],
    "victims": ["string"],
    "witnesses": ["string"],
    "locations": ["string"],
    "dates": ["string"]
  },
  "charges": ["string"],
  "evidence": ["string"],
  "timeline": [
    {
      "date": "string",
      "event": "string"
    }
  ],
  "caseType": "string (enum: criminal, civil)",
  "parsedAt": "timestamp"
}
```

---

### roles
Stores fixed agent role assignments for each session.

**Document ID**: `{sessionId}_{agentId}`

**Fields**:
```json
{
  "sessionId": "string (UUID)",
  "agentId": "string",
  "agentType": "string (fixed)",
  "roleType": "string (enum: judge, prosecutor, defense, accused, investigator)",
  "name": "string",
  "context": "string",
  "personality": {
    "traits": ["string"],
    "speaking_style": "string",
    "approach": "string"
  },
  "assignedAt": "timestamp"
}
```

**Indexes**:
- `sessionId` (ascending)
- `roleType` (ascending)

---

### dynamic_agent_allocations
Stores dynamic agent role assignments for each session.

**Document ID**: `{sessionId}_{agentId}`

**Fields**:
```json
{
  "sessionId": "string (UUID)",
  "agentId": "string",
  "agentType": "string (dynamic)",
  "roleType": "string (enum: witness, medical_expert, victim, additional_investigator)",
  "name": "string",
  "context": "string",
  "expertise": "string",
  "behavior": {
    "traits": ["string"],
    "speaking_style": "string",
    "knowledge_scope": "string"
  },
  "memory": [
    {
      "stage": "string",
      "response": "string"
    }
  ],
  "assignedAt": "timestamp",
  "releasedAt": "timestamp (optional)"
}
```

**Indexes**:
- `sessionId` (ascending)
- `agentId` (ascending)
- `releasedAt` (ascending, for finding available agents)

---

### messages
Stores all courtroom debate messages.

**Document ID**: `{messageId}` (UUID)

**Fields**:
```json
{
  "sessionId": "string (UUID)",
  "messageId": "string (UUID)",
  "agentId": "string",
  "agentRole": "string",
  "agentName": "string",
  "content": "string",
  "tone": "string (enum: assertive, questioning, defensive, neutral, authoritative)",
  "emotion": "string (enum: confident, concerned, angry, calm, solemn)",
  "timestamp": "timestamp",
  "stage": "string (enum: opening, examination, cross, closing, verdict)",
  "messageType": "string (enum: statement, question, objection, response)",
  "references": ["string (optional)"],
  "legalCitations": [
    {
      "jurisdiction": "string",
      "section": "string",
      "description": "string"
    }
  ]
}
```

**Indexes**:
- `sessionId` + `timestamp` (composite, ascending)
- `sessionId` + `stage` (composite)

---

### outputs
Stores generated video and PDF URLs.

**Document ID**: `{sessionId}`

**Fields**:
```json
{
  "sessionId": "string (UUID)",
  "videoUrl": "string (gs:// URL, optional)",
  "pdfUrl": "string (gs:// URL, optional)",
  "videoStatus": "string (enum: generating, ready, error)",
  "pdfStatus": "string (enum: generating, ready, error)",
  "videoProgress": "number (0-100)",
  "pdfProgress": "number (0-100)",
  "generatedAt": "timestamp",
  "errorMessage": "string (optional)"
}
```

**Indexes**:
- `sessionId` (ascending)
- `videoStatus` (ascending)
- `pdfStatus` (ascending)

---

## Security Rules

```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    
    // Sessions - users can only access their own sessions
    match /sessions/{sessionId} {
      allow read: if request.auth != null && 
                     (resource.data.userId == request.auth.uid || 
                      request.auth.token.admin == true);
      allow create: if request.auth != null;
      allow update: if request.auth != null && 
                       (resource.data.userId == request.auth.uid || 
                        request.auth.token.admin == true);
    }
    
    // Parsed cases - read only for session owner
    match /parsed_cases/{sessionId} {
      allow read: if request.auth != null && 
                     exists(/databases/$(database)/documents/sessions/$(sessionId)) &&
                     get(/databases/$(database)/documents/sessions/$(sessionId)).data.userId == request.auth.uid;
      allow write: if request.auth.token.service == true; // Only services can write
    }
    
    // Roles - read only for session owner
    match /roles/{roleId} {
      allow read: if request.auth != null;
      allow write: if request.auth.token.service == true;
    }
    
    // Dynamic agent allocations - service only
    match /dynamic_agent_allocations/{allocationId} {
      allow read: if request.auth != null;
      allow write: if request.auth.token.service == true;
    }
    
    // Messages - read only for session owner
    match /messages/{messageId} {
      allow read: if request.auth != null;
      allow write: if request.auth.token.service == true;
    }
    
    // Outputs - read only for session owner
    match /outputs/{sessionId} {
      allow read: if request.auth != null && 
                     exists(/databases/$(database)/documents/sessions/$(sessionId)) &&
                     get(/databases/$(database)/documents/sessions/$(sessionId)).data.userId == request.auth.uid;
      allow write: if request.auth.token.service == true;
    }
  }
}
```

## Initialization Script

To initialize Firestore collections and indexes, run:

```bash
firebase deploy --only firestore:rules,firestore:indexes
```
