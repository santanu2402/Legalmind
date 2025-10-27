# Frontend Architecture - Complete Documentation

## Table of Contents
1. [Overview](#overview)
2. [Technology Stack](#technology-stack)
3. [Project Structure](#project-structure)
4. [Architecture](#architecture)
5. [Pages and Routing](#pages-and-routing)
6. [Components](#components)
7. [State Management](#state-management)
8. [API Integration](#api-integration)
9. [WebSocket Communication](#websocket-communication)
10. [Styling and Theming](#styling-and-theming)
11. [Type System](#type-system)
12. [Performance Optimization](#performance-optimization)
13. [Error Handling](#error-handling)
14. [Testing](#testing)
15. [Deployment](#deployment)
16. [Development Guide](#development-guide)
17. [Troubleshooting](#troubleshooting)

---

## Overview

The LegalMind frontend is a modern, responsive web application built with Next.js 14 and React 18. It provides an immersive courtroom simulation experience with real-time debate streaming, document upload, and comprehensive case results.

### Key Features

- **Document Upload**: Drag-and-drop interface for legal case documents (PDF, DOC, DOCX)
- **Real-Time Debate**: WebSocket-powered live courtroom proceedings
- **Multi-Agent Visualization**: Color-coded agent roles with emotion indicators
- **Video Playback**: Cinematic courtroom replay videos
- **PDF Reports**: Comprehensive case summary reports with embedded viewer
- **Responsive Design**: Mobile-first approach with Tailwind CSS
- **Accessibility**: WCAG 2.1 compliant with keyboard navigation
- **Text-to-Speech**: Optional voice narration for courtroom proceedings

### Service Information

| Property | Value |
|----------|-------|
| **Name** | LegalMind Frontend |
| **Framework** | Next.js 14 (App Router) |
| **Language** | TypeScript 5.3 |
| **Port** | 3000 (development) |
| **Build Output** | Static/SSR hybrid |
| **Deployment** | Vercel / Cloud Run |

---

## Technology Stack

### Core Technologies


| Technology | Version | Purpose |
|------------|---------|---------|
| **Next.js** | 14.0.3 | React framework with App Router, SSR, and routing |
| **React** | 18.2.0 | UI library for component-based architecture |
| **TypeScript** | 5.3.2 | Type-safe JavaScript with enhanced IDE support |
| **Tailwind CSS** | 3.3.5 | Utility-first CSS framework for rapid styling |
| **Axios** | 1.6.2 | HTTP client for API communication |
| **React Dropzone** | 14.2.3 | File upload with drag-and-drop |
| **Lucide React** | 0.294.0 | Modern icon library |
| **React PDF** | 7.5.1 | PDF viewing and rendering |

### Development Tools

| Tool | Purpose |
|------|---------|
| **ESLint** | Code linting and quality checks |
| **PostCSS** | CSS processing and optimization |
| **Autoprefixer** | Automatic vendor prefixing |

### Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (iOS Safari 14+, Chrome Android 90+)

---

## Project Structure

```
frontend/
├── src/
│   ├── app/                          # Next.js App Router pages
│   │   ├── layout.tsx                # Root layout with header/footer
│   │   ├── page.tsx                  # Home page (landing + upload modal)
│   │   ├── globals.css               # Global styles and Tailwind
│   │   ├── upload/
│   │   │   └── page.tsx              # Dedicated upload page
│   │   ├── chat/
│   │   │   └── [sessionId]/
│   │   │       └── page.tsx          # Real-time courtroom debate
│   │   └── results/
│   │       └── [sessionId]/
│   │           └── page.tsx          # Video and PDF results
│   ├── components/
│   │   ├── MessageBubble.tsx         # Courtroom message display
│   │   └── StageProgress.tsx         # Debate stage indicator
│   ├── lib/
│   │   ├── api.ts                    # API client and HTTP functions
│   │   ├── websocket-native.ts       # WebSocket client class
│   │   └── utils.ts                  # Utility functions
│   └── types/
│       └── index.ts                  # TypeScript type definitions
├── public/                           # Static assets
│   ├── images/                       # Images and graphics
│   └── sounds/                       # Audio files
├── package.json                      # Dependencies and scripts
├── tsconfig.json                     # TypeScript configuration
├── tailwind.config.js               # Tailwind CSS configuration
├── next.config.js                    # Next.js configuration
└── .env.local                        # Environment variables


```

---

## Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "Frontend Application"
        direction TB
        
        subgraph "Pages"
            HP[Home Page<br/>Landing + Upload]
            UP[Upload Page<br/>Document Upload]
            CP[Chat Page<br/>Real-time Debate]
            RP[Results Page<br/>Video + PDF]
        end
        
        subgraph "Components"
            MB[MessageBubble<br/>Agent Messages]
            SP[StageProgress<br/>Debate Stages]
        end
        
        subgraph "Services"
            API[API Client<br/>HTTP Requests]
            WS[WebSocket Client<br/>Real-time Updates]
            UTILS[Utilities<br/>Helper Functions]
        end
    end
    
    subgraph "Backend Services"
        AG[API Gateway<br/>:8000]
        AO[Agent Orchestrator<br/>:8003 WebSocket]
    end
    
    HP --> UP
    UP --> API
    UP --> CP
    CP --> WS
    CP --> MB
    CP --> SP
    CP --> RP
    RP --> API
    
    API <-->|HTTP| AG
    WS <-->|WebSocket| AO
    
    style HP fill:#E8F5E9
    style UP fill:#FFF3E0
    style CP fill:#FCE4EC
    style RP fill:#E3F2FD
    style API fill:#4A90E2,color:#fff
    style WS fill:#9B59B6,color:#fff
```

### Component Hierarchy

```mermaid
graph TB
    subgraph "App Structure"
        L[layout.tsx<br/>Root Layout]
        
        subgraph "Pages"
            H[page.tsx<br/>Home/Landing]
            U[upload/page.tsx<br/>Upload Form]
            C[chat/[sessionId]/page.tsx<br/>Debate Stream]
            R[results/[sessionId]/page.tsx<br/>Results View]
        end
        
        subgraph "Components"
            MB[MessageBubble.tsx<br/>Message Display]
            SP[StageProgress.tsx<br/>Stage Indicator]
        end
    end
    
    L --> H
    L --> U
    L --> C
    L --> R
    C --> MB
    C --> SP
    
    style L fill:#4A90E2,color:#fff
    style C fill:#50C878,color:#fff
    style MB fill:#9B59B6,color:#fff
```

### Data Flow

```mermaid
sequenceDiagram
    participant User
    participant HomePage
    participant API
    participant ChatPage
    participant WebSocket
    participant ResultsPage

    User->>HomePage: Upload document
    HomePage->>API: POST /api/upload
    API-->>HomePage: sessionId
    HomePage->>ChatPage: Navigate to /chat/{sessionId}
    
    ChatPage->>WebSocket: Connect
    WebSocket-->>ChatPage: agent_message events
    ChatPage->>User: Display messages
    
    WebSocket-->>ChatPage: status_update: VERDICT_ANNOUNCED
    ChatPage->>ResultsPage: Navigate to /results/{sessionId}
    
    ResultsPage->>API: GET /api/results/{sessionId}
    API-->>ResultsPage: videoUrl, pdfUrl
    ResultsPage->>User: Display video & PDF
```

---

## Pages and Routing

### 1. Home Page (`app/page.tsx`)

**Route**: `/`

**Purpose**: Landing page with hero section, features, and upload modal

**Key Features**:
- Hero section with animated gavel icon
- Feature cards showcasing capabilities
- "How It Works" timeline
- Upload modal with drag-and-drop
- Real-time upload progress
- Status polling during processing

**State Management**:
```typescript
const [showUploadModal, setShowUploadModal] = useState(false);
const [uploadState, setUploadState] = useState<UploadState>({
  file: null,
  sessionId: null,
  uploadStatus: 'idle',
  errorMessage: null,
});
```

**User Flow**:
1. User lands on homepage
2. Clicks "Try It Now" button
3. Upload modal opens
4. User drags/drops or selects file
5. File validates (type, size)
6. User clicks "Begin Courtroom Simulation"
7. File uploads with progress indicator
8. Status polling begins
9. Auto-redirect to chat page when ready

### 2. Upload Page (`app/upload/page.tsx`)

**Route**: `/upload`

**Purpose**: Dedicated upload interface without landing page content

**Key Features**:
- Full-page upload interface
- Back button to home
- Info cards explaining process
- Same upload logic as home modal

**State Management**: Same as Home Page

### 3. Chat Page (`app/chat/[sessionId]/page.tsx`)

**Route**: `/chat/[sessionId]`

**Purpose**: Real-time courtroom debate streaming

**Key Features**:
- WebSocket connection to Agent Orchestrator
- Real-time message display
- Stage progress indicator
- Text-to-speech narration (optional)
- Ambient sound effects (optional)
- Auto-scroll to latest message
- Connection status indicator

**State Management**:
```typescript
const [chatState, setChatState] = useState<ChatState>({
  sessionId,
  messages: [],
  currentStage: 'opening',
  activeAgent: null,
  isComplete: false,
});
const [isConnected, setIsConnected] = useState(false);
const [soundEnabled, setSoundEnabled] = useState(true);
const [ttsEnabled, setTtsEnabled] = useState(true);
```

### 4. Results Page (`app/results/[sessionId]/page.tsx`)

**Route**: `/results/[sessionId]`

**Purpose**: Display video and PDF results

**Key Features**:
- Video player with controls
- PDF viewer (embedded iframe)
- Download buttons
- Generation progress tracking
- Status indicators

**State Management**:
```typescript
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

---

## Components

### 1. MessageBubble (`components/MessageBubble.tsx`)

**Purpose**: Display individual courtroom messages with role-based styling

**Props**:
```typescript
interface MessageBubbleProps {
  message: CourtMessage;
}
```

**Features**:
- Role-based color coding
- Emotion indicators
- Legal citations display
- Tone indicators
- Timestamp formatting

**Styling**:
```typescript
const getRoleBadgeStyle = (role: string) => {
  const styleMap = {
    judge: { bg: '#1e293b', text: '#ffffff' },
    prosecutor: { bg: '#b91c1c', text: '#ffffff' },
    defense: { bg: '#1d4ed8', text: '#ffffff' },
    witness: { bg: '#16a34a', text: '#ffffff' },
    // ... more roles
  };
  return styleMap[role] || { bg: '#6b7280', text: '#ffffff' };
};
```

### 2. StageProgress (`components/StageProgress.tsx`)

**Purpose**: Visual indicator of debate progression

**Features**:
- Stage progression display
- Current stage highlighting
- Completion markers

**Stages**:
- Opening Statements
- Witness Examination
- Cross-Examination
- Closing Arguments
- Verdict Announcement

---

## State Management

### Local State Pattern

The application uses React hooks for state management:

**useState**: Component-local state
```typescript
const [messages, setMessages] = useState<CourtMessage[]>([]);
const [isConnected, setIsConnected] = useState(false);
```

**useEffect**: Side effects and lifecycle
```typescript
useEffect(() => {
  const ws = new CourtroomWebSocket(sessionId);
  ws.connect();
  return () => ws.disconnect();
}, [sessionId]);
```

**useRef**: DOM references and mutable values
```typescript
const messagesEndRef = useRef<HTMLDivElement>(null);
const wsRef = useRef<CourtroomWebSocket | null>(null);
```

**useCallback**: Memoized callbacks
```typescript
const handleUpload = useCallback(async () => {
  // Upload logic
}, [file]);
```

### State Flow

```
Upload State → Processing State → Chat State → Results State
     ↓              ↓                ↓              ↓
   File          SessionId        Messages      Video/PDF
```

---

## API Integration

### HTTP Client Configuration

```typescript
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_URL,
  timeout: 90000,
  headers: {
    'Content-Type': 'application/json',
  },
});
```

### API Functions

**1. Upload Document**
```typescript
export const uploadCaseDocument = async (file: File): Promise<UploadResponse> => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await apiClient.post('/api/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
};
```

**2. Get Session Status**
```typescript
export const getSessionStatus = async (sessionId: string): Promise<StatusResponse> => {
  const response = await apiClient.get(`/api/status/${sessionId}`);
  return response.data;
};
```

**3. Get Results**
```typescript
export const getResults = async (sessionId: string): Promise<ResultsResponse> => {
  const response = await apiClient.get(`/api/results/${sessionId}`);
  return response.data;
};
```

**4. Trigger Outputs**
```typescript
export const triggerOutputs = async (sessionId: string): Promise<void> => {
  await apiClient.post(`/api/trigger-outputs/${sessionId}`);
};
```

### Polling Functions

**Status Polling**:
```typescript
export const pollStatus = (
  sessionId: string,
  onUpdate: (status: StatusResponse) => void,
  interval: number = 2000
): (() => void) => {
  const intervalId = setInterval(async () => {
    const status = await getSessionStatus(sessionId);
    onUpdate(status);
    if (status.status === 'COMPLETED' || status.status === 'ERROR') {
      clearInterval(intervalId);
    }
  }, interval);
  return () => clearInterval(intervalId);
};
```

---

## WebSocket Communication

### WebSocket Client Class

```typescript
export class CourtroomWebSocket {
  private ws: WebSocket | null = null;
  private sessionId: string;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;

  constructor(sessionId: string) {
    this.sessionId = sessionId;
  }

  connect() {
    const wsUrl = `${WS_BASE_URL}/courtroom/${this.sessionId}`;
    this.ws = new WebSocket(wsUrl);
    
    this.ws.onopen = () => {
      console.log('WebSocket connected');
      this.reconnectAttempts = 0;
    };
    
    this.ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      this.handleMessage(data);
    };
    
    this.ws.onclose = (event) => {
      if (event.code !== 1000 && this.reconnectAttempts < this.maxReconnectAttempts) {
        const delay = Math.min(1000 * Math.pow(2, this.reconnectAttempts), 5000);
        setTimeout(() => {
          this.reconnectAttempts++;
          this.connect();
        }, delay);
      }
    };
  }
}
```

### Message Types

```typescript
interface WSMessage {
  type: 'agent_message' | 'status_update' | 'error';
  message?: CourtMessage;
  status?: string;
  error?: string;
}
```

### Reconnection Strategy

- Exponential backoff: 1s, 2s, 4s, 5s, 5s
- Maximum 5 attempts
- Automatic cleanup on success

---

## Styling and Theming

### Judicial Theme Colors

```css
:root {
  --judicial-50: #f8f7f4;
  --judicial-100: #edeae3;
  --judicial-200: #d9d4c7;
  --judicial-600: #8b7355;
  --judicial-700: #6b5744;
  --judicial-800: #4a3d2f;
  --judicial-900: #2d2419;
  --courtroom-gold: #d4af37;
}
```

### Agent Role Colors

```typescript
const roleColors = {
  judge: '#1e293b',      // Dark slate
  prosecutor: '#b91c1c', // Red
  defense: '#1d4ed8',    // Blue
  witness: '#16a34a',    // Green
  investigator: '#9333ea', // Purple
  accused: '#4b5563',    // Gray
  medical_expert: '#0d9488', // Teal
  victim: '#ea580c'      // Orange
};
```

### Custom CSS Classes

```css
.btn-judicial {
  @apply px-6 py-3 bg-judicial-800 text-white font-semibold rounded-lg 
         hover:bg-judicial-700 transition-colors duration-200;
}

.card-judicial {
  @apply bg-white rounded-xl shadow-xl border border-judicial-200 p-6 
         hover:shadow-2xl transition-shadow duration-300;
}

.message-bubble {
  @apply rounded-xl p-5 shadow-lg mb-5 fade-in 
         hover:shadow-xl transition-all duration-300 
         border-l-4 border-judicial-600;
}
```

### Animations

```css
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.fade-in {
  animation: fadeIn 0.5s ease-out;
}

@keyframes gavel-strike {
  0%, 100% { transform: rotate(0deg); }
  25% { transform: rotate(-15deg); }
  75% { transform: rotate(15deg); }
}

.gavel-animate {
  animation: gavel-strike 1s ease-in-out infinite;
}
```

---

## Type System

### Core Types

```typescript
// Upload state
interface UploadState {
  file: File | null;
  sessionId: string | null;
  uploadStatus: 'idle' | 'uploading' | 'processing' | 'error';
  errorMessage: string | null;
}

// Chat state
interface ChatState {
  sessionId: string;
  messages: CourtMessage[];
  currentStage: string;
  activeAgent: string | null;
  isComplete: boolean;
}

// Results state
interface ResultsState {
  sessionId: string;
  videoUrl: string | null;
  pdfUrl: string | null;
  videoStatus: 'generating' | 'ready' | 'error';
  pdfStatus: 'generating' | 'ready' | 'error';
  videoProgress: number;
  pdfProgress: number;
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

## Performance Optimization

### Code Splitting

```typescript
// Automatic route-based splitting with Next.js
// Each page is a separate bundle

// Dynamic imports for heavy components
const VideoPlayer = dynamic(() => import('./VideoPlayer'), {
  loading: () => <Loader />,
  ssr: false
});
```

### Memoization

```typescript
// Memoize expensive calculations
const processedMessages = useMemo(() => {
  return messages.map(msg => ({
    ...msg,
    processedContent: processContent(msg.content)
  }));
}, [messages]);

// Memoize callbacks
const handleMessage = useCallback((message: CourtMessage) => {
  setMessages(prev => [...prev, message]);
}, []);
```

### Image Optimization

```typescript
import Image from 'next/image';

<Image
  src="/logo.png"
  alt="LegalMind"
  width={200}
  height={100}
  priority // For above-the-fold images
/>
```

---

## Error Handling

### API Error Handling

```typescript
const handleApiError = (error: unknown): never => {
  if (axios.isAxiosError(error)) {
    const message = error.response?.data?.detail || 
                   error.response?.data?.message || 
                   error.message || 
                   'An unexpected error occurred';
    throw new Error(message);
  }
  throw error;
};
```

### Component Error Boundaries

```typescript
// app/error.tsx
'use client'

export default function Error({
  error,
  reset,
}: {
  error: Error & { digest?: string }
  reset: () => void
}) {
  return (
    <div className="container mx-auto p-8">
      <Card>
        <CardHeader>
          <CardTitle className="text-destructive">
            Something went wrong!
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="mb-4">{error.message}</p>
          <Button onClick={reset}>Try again</Button>
        </CardContent>
      </Card>
    </div>
  );
}
```

### WebSocket Error Handling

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

## Testing

### Unit Testing

```bash
# Run unit tests
npm test

# Watch mode
npm test -- --watch

# Coverage report
npm test -- --coverage
```

### Test Example

```typescript
import { render, screen } from '@testing-library/react';
import MessageBubble from '@/components/MessageBubble';

describe('MessageBubble', () => {
  it('renders message content', () => {
    const message = {
      id: '1',
      agentName: 'Judge Williams',
      agentRole: 'judge',
      content: 'Court is in session',
      // ... other props
    };
    
    render(<MessageBubble message={message} />);
    expect(screen.getByText('Court is in session')).toBeInTheDocument();
  });
});
```

---

## Deployment

### Vercel Deployment (Recommended)

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel

# Production deployment
vercel --prod
```

**Environment Variables**:
```bash
NEXT_PUBLIC_API_URL=https://api.legalmind.com
NEXT_PUBLIC_WS_URL=wss://ws.legalmind.com
```

### Docker Deployment

```dockerfile
FROM node:18-alpine AS base

# Install dependencies
FROM base AS deps
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm ci

# Build application
FROM base AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN npm run build

# Production image
FROM base AS runner
WORKDIR /app
ENV NODE_ENV production

COPY --from=builder /app/public ./public
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static

EXPOSE 3000
ENV PORT 3000

CMD ["node", "server.js"]
```

### Static Export

```javascript
// next.config.js
const nextConfig = {
  output: 'export',
  trailingSlash: true,
  images: {
    unoptimized: true
  }
}

module.exports = nextConfig
```

---

## Development Guide

### Setup

```bash
# Clone repository
git clone <repository-url>
cd frontend

# Install dependencies
npm install

# Set up environment
cp .env.example .env.local

# Start development server
npm run dev
```

### Development Scripts

```json
{
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint",
    "type-check": "tsc --noEmit"
  }
}
```

### Code Quality

**ESLint Configuration**:
```javascript
{
  "extends": ["next/core-web-vitals"],
  "rules": {
    "@typescript-eslint/no-unused-vars": "error",
    "react-hooks/exhaustive-deps": "warn"
  }
}
```

---

## Troubleshooting

### Common Issues

**1. WebSocket Connection Fails**
```
Error: WebSocket connection to 'ws://localhost:8003' failed
```
**Solution**: Ensure Agent Orchestrator is running on port 8003

**2. Upload Fails**
```
Error: 413 Payload Too Large
```
**Solution**: Check file size (<10MB) and type (PDF, DOC, DOCX)

**3. Video/PDF Not Loading**
```
Error: Failed to load resource
```
**Solution**: Check Cloud Storage URLs and CORS configuration

### Debug Mode

```typescript
// Enable debug logging
const DEBUG = true;

if (DEBUG) {
  console.log('WebSocket message:', data);
  console.log('API response:', response);
}
```

### Performance Issues

- Check bundle size with `npm run analyze`
- Use React DevTools Profiler
- Monitor network requests
- Check WebSocket message frequency

---

**Last Updated**: 2025-01-27  
**Version**: 1.0.0  
**Maintainer**: LegalMind Team

