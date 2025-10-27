# Pages and Components - Detailed Documentation

## Table of Contents
1. [Pages Overview](#pages-overview)
2. [Home Page](#home-page)
3. [Upload Page](#upload-page)
4. [Chat Page](#chat-page)
5. [Results Page](#results-page)
6. [Components](#components)
7. [Layout](#layout)

---

## Pages Overview

The LegalMind frontend uses Next.js 14 App Router for file-based routing. Each page is a React Server Component by default, with client components marked with `'use client'` directive.

### Routing Structure

```
/                           → Home page (landing + upload modal)
/upload                     → Dedicated upload page
/chat/[sessionId]          → Real-time courtroom debate
/results/[sessionId]       → Video and PDF results
```

---

## Home Page

**File**: `src/app/page.tsx`  
**Route**: `/`  
**Type**: Client Component

### Purpose

Landing page that showcases the LegalMind platform with a hero section, feature cards, "How It Works" timeline, and an integrated upload modal.

### Key Features

1. **Hero Section**
   - Animated gavel icon (⚖️)
   - Project name and tagline
   - Call-to-action buttons
   - Statistics display

2. **Features Section**
   - 6 feature cards with icons
   - Hover effects and animations
   - Responsive grid layout

3. **How It Works Section**
   - 4-step timeline
   - Visual progression indicators
   - Responsive layout (vertical on mobile, horizontal on desktop)

4. **Upload Modal**
   - Drag-and-drop file upload
   - File validation
   - Upload progress tracking
   - Status polling
   - Auto-redirect to chat page

### State Management

```typescript
interface UploadState {
  file: File | null;
  sessionId: string | null;
  uploadStatus: 'idle' | 'uploading' | 'processing' | 'error';
  errorMessage: string | null;
}

const [showUploadModal, setShowUploadModal] = useState(false);
const [uploadState, setUploadState] = useState<UploadState>({
  file: null,
  sessionId: null,
  uploadStatus: 'idle',
  errorMessage: null,
});
```

### Upload Flow

```mermaid
sequenceDiagram
    participant User
    participant HomePage
    participant Dropzone
    participant API
    participant ChatPage

    User->>HomePage: Click "Try It Now"
    HomePage->>User: Show upload modal
    User->>Dropzone: Drag/drop file
    Dropzone->>HomePage: File selected
    HomePage->>HomePage: Validate file
    User->>HomePage: Click "Begin Simulation"
    HomePage->>API: POST /api/upload
    API-->>HomePage: sessionId
    HomePage->>HomePage: Start status polling
    loop Every 2 seconds
        HomePage->>API: GET /api/status/{sessionId}
        API-->>HomePage: status
    end
    API-->>HomePage: status: DEBATE_IN_PROGRESS
    HomePage->>ChatPage: Navigate to /chat/{sessionId}
```

### File Validation

```typescript
const validateFile = (file: File): { valid: boolean; error?: string } => {
  const MAX_SIZE = 10 * 1024 * 1024; // 10MB
  const ALLOWED_TYPES = [
    'application/pdf',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  ];

  if (!ALLOWED_TYPES.includes(file.type)) {
    return {
      valid: false,
      error: 'Invalid file type. Please upload a PDF, DOC, or DOCX file.',
    };
  }

  if (file.size > MAX_SIZE) {
    return {
      valid: false,
      error: 'File size exceeds 10MB limit.',
    };
  }

  return { valid: true };
};
```

### Key Functions

**openUploadModal()**
- Opens the upload modal
- Resets upload state

**handleUpload()**
- Validates file
- Uploads to API Gateway
- Starts status polling
- Redirects when ready

**pollStatus()**
- Polls session status every 2 seconds
- Updates UI with current status
- Stops when debate starts or error occurs

---

## Upload Page

**File**: `src/app/upload/page.tsx`  
**Route**: `/upload`  
**Type**: Client Component

### Purpose

Dedicated upload page with a cleaner, focused interface for document upload without the landing page content.

### Differences from Home Page

- No hero section or feature cards
- Full-page upload interface
- Back button to return home
- Info cards explaining the process
- Same upload logic as home page modal

### Layout

```
┌─────────────────────────────────────┐
│ ← Back to Home                      │
├─────────────────────────────────────┤
│         ⚖️ (Animated Gavel)         │
│      Upload Your Case               │
│   (Description text)                │
├─────────────────────────────────────┤
│                                     │
│   ┌───────────────────────────┐   │
│   │   Drag & Drop Zone        │   │
│   │   or Click to Browse      │   │
│   └───────────────────────────┘   │
│                                     │
│   [Begin Courtroom Simulation]     │
├─────────────────────────────────────┤
│  📄 Analysis  │  👥 Roles  │  ⚖️ Debate │
└─────────────────────────────────────┘
```

---

## Chat Page

**File**: `src/app/chat/[sessionId]/page.tsx`  
**Route**: `/chat/[sessionId]`  
**Type**: Client Component

### Purpose

Real-time courtroom debate streaming page with WebSocket connection, message display, stage progress, and optional text-to-speech narration.

### Key Features

1. **WebSocket Connection**
   - Connects to Agent Orchestrator
   - Receives real-time messages
   - Auto-reconnection with exponential backoff
   - Connection status indicator

2. **Message Display**
   - Scrollable message list
   - Auto-scroll to latest message
   - Role-based color coding
   - Emotion indicators
   - Legal citations

3. **Stage Progress**
   - Visual indicator of debate stages
   - Current stage highlighting
   - Stage completion markers

4. **Text-to-Speech**
   - Optional voice narration
   - Role-based voice characteristics
   - Speaking indicator
   - Toggle on/off

5. **Ambient Sound**
   - Optional courtroom ambient sound
   - Volume control
   - Toggle on/off

### State Management

```typescript
interface ChatState {
  sessionId: string;
  messages: CourtMessage[];
  currentStage: string;
  activeAgent: string | null;
  isComplete: boolean;
}

const [chatState, setChatState] = useState<ChatState>({
  sessionId,
  messages: [],
  currentStage: 'opening',
  activeAgent: null,
  isComplete: false,
});

const [isConnected, setIsConnected] = useState(false);
const [error, setError] = useState<string | null>(null);
const [soundEnabled, setSoundEnabled] = useState(true);
const [ttsEnabled, setTtsEnabled] = useState(true);
const [isSpeaking, setIsSpeaking] = useState(false);
```

### WebSocket Integration

```typescript
useEffect(() => {
  const ws = new CourtroomWebSocket(sessionId);
  wsRef.current = ws;

  ws.onMessage((message: CourtMessage) => {
    setChatState(prev => ({
      ...prev,
      messages: [...prev.messages, message],
      activeAgent: message.agentId,
      currentStage: message.stage,
    }));
  });

  ws.onStatus((status: string) => {
    if (status === 'VERDICT_ANNOUNCED') {
      setChatState(prev => ({ ...prev, isComplete: true }));
    }
  });

  ws.onError((error: string) => {
    setError(error);
  });

  ws.connect();
  setIsConnected(true);

  return () => {
    ws.disconnect();
  };
}, [sessionId]);
```

### Text-to-Speech Implementation

```typescript
useEffect(() => {
  if (!ttsEnabled || chatState.messages.length === 0) return;

  const lastMessage = chatState.messages[chatState.messages.length - 1];
  const utterance = new SpeechSynthesisUtterance(lastMessage.content);

  // Role-based voice characteristics
  if (lastMessage.agentRole === 'judge') {
    utterance.pitch = 0.8;
    utterance.rate = 0.9;
    utterance.volume = 1.0;
  } else if (lastMessage.agentRole === 'prosecutor') {
    utterance.pitch = 1.0;
    utterance.rate = 1.0;
  } else if (lastMessage.agentRole === 'defense') {
    utterance.pitch = 1.1;
    utterance.rate = 1.0;
  }

  utterance.onstart = () => setIsSpeaking(true);
  utterance.onend = () => setIsSpeaking(false);

  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(utterance);
}, [chatState.messages, ttsEnabled]);
```

### Auto-Scroll

```typescript
const messagesEndRef = useRef<HTMLDivElement>(null);

const scrollToBottom = () => {
  messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
};

useEffect(() => {
  scrollToBottom();
}, [chatState.messages]);
```

---

## Results Page

**File**: `src/app/results/[sessionId]/page.tsx`  
**Route**: `/results/[sessionId]`  
**Type**: Client Component

### Purpose

Display final case results with video playback, PDF report viewing, and download functionality.

### Key Features

1. **Video Player**
   - HTML5 video element
   - Playback controls
   - Poster image
   - Download button
   - Generation progress indicator

2. **PDF Viewer**
   - Embedded iframe
   - Full-screen viewing
   - Download button
   - Generation progress indicator

3. **Status Tracking**
   - Real-time generation progress
   - Status indicators (generating, ready, error)
   - Progress bars
   - Error messages

4. **Actions**
   - Download video
   - Download PDF
   - Start new simulation
   - View debate transcript

### State Management

```typescript
interface ResultsState {
  sessionId: string;
  videoUrl: string | null;
  pdfUrl: string | null;
  videoStatus: 'generating' | 'ready' | 'error';
  pdfStatus: 'generating' | 'ready' | 'error';
  videoProgress: number;
  pdfProgress: number;
}

const [resultsState, setResultsState] = useState<ResultsState>({
  sessionId,
  videoUrl: null,
  pdfUrl: null,
  videoStatus: 'generating',
  pdfStatus: 'generating',
  videoProgress: 0,
  pdfProgress: 0,
});
```

### Results Polling

```typescript
useEffect(() => {
  const fetchResults = async () => {
    try {
      // Trigger output generation
      await triggerOutputs(sessionId);

      // Fetch current results
      const results = await getResults(sessionId);
      setResultsState({
        sessionId,
        videoUrl: results.videoUrl,
        pdfUrl: results.pdfUrl,
        videoStatus: results.videoStatus,
        pdfStatus: results.pdfStatus,
        videoProgress: results.videoStatus === 'ready' ? 100 : 0,
        pdfProgress: results.pdfStatus === 'ready' ? 100 : 0,
      });

      // Poll if still generating
      if (results.videoStatus === 'generating' || results.pdfStatus === 'generating') {
        const cleanup = pollResults(sessionId, (updatedResults) => {
          setResultsState({
            sessionId,
            videoUrl: updatedResults.videoUrl,
            pdfUrl: updatedResults.pdfUrl,
            videoStatus: updatedResults.videoStatus,
            pdfStatus: updatedResults.pdfStatus,
            videoProgress: updatedResults.videoStatus === 'ready' ? 100 : 0,
            pdfProgress: updatedResults.pdfStatus === 'ready' ? 100 : 0,
          });
        });

        return () => cleanup();
      }
    } catch (err) {
      setError(err.message);
    }
  };

  fetchResults();
}, [sessionId]);
```

### Download Functionality

```typescript
const handleDownload = (url: string, filename: string) => {
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
};
```

