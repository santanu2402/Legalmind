// Session and Status Types
export type SessionStatus = 
  | 'CREATED'
  | 'PARSING'
  | 'ROLE_ASSIGNMENT'
  | 'DEBATE_IN_PROGRESS'
  | 'VERDICT_ANNOUNCED'
  | 'GENERATING_OUTPUTS'
  | 'COMPLETED'
  | 'ERROR';

export type DebateStage = 
  | 'opening'
  | 'examination'
  | 'cross'
  | 'closing'
  | 'verdict';

export type AgentRole = 
  | 'judge'
  | 'prosecutor'
  | 'defense'
  | 'witness'
  | 'investigator'
  | 'accused'
  | 'medical_expert'
  | 'victim';

export type MessageTone = 
  | 'assertive'
  | 'questioning'
  | 'defensive'
  | 'neutral'
  | 'authoritative';

export type MessageEmotion = 
  | 'confident'
  | 'concerned'
  | 'angry'
  | 'calm'
  | 'solemn';

// Upload State
export interface UploadState {
  file: File | null;
  sessionId: string | null;
  uploadStatus: 'idle' | 'uploading' | 'processing' | 'complete' | 'error';
  errorMessage: string | null;
}

// Session
export interface Session {
  sessionId: string;
  status: SessionStatus;
  createdAt: Date;
  updatedAt: Date;
  documentUrl: string;
  currentStage?: DebateStage;
  jurisdiction?: 'india' | 'us';
  userId?: string;
}

// Court Message
export interface CourtMessage {
  id: string;
  sessionId: string;
  agentId: string;
  agentRole: AgentRole;
  agentName: string;
  content: string;
  tone: MessageTone;
  emotion: MessageEmotion;
  timestamp: Date;
  stage: DebateStage;
  messageType?: 'statement' | 'question' | 'objection' | 'response';
  references?: string[];
  legalCitations?: LegalCitation[];
}

export interface LegalCitation {
  jurisdiction: 'india' | 'us';
  section: string;
  description: string;
}

// Chat State
export interface ChatState {
  sessionId: string;
  messages: CourtMessage[];
  currentStage: DebateStage;
  activeAgent: string | null;
  isComplete: boolean;
}

// Results State
export interface ResultsState {
  sessionId: string;
  videoUrl: string | null;
  pdfUrl: string | null;
  videoStatus: 'generating' | 'ready' | 'error';
  pdfStatus: 'generating' | 'ready' | 'error';
  videoProgress: number;
  pdfProgress: number;
}

// API Response Types
export interface UploadResponse {
  sessionId: string;
  status: SessionStatus;
  message: string;
}

export interface StatusResponse {
  sessionId: string;
  status: SessionStatus;
  currentStage?: DebateStage;
  progress?: number;
  message?: string;
}

export interface ResultsResponse {
  sessionId: string;
  videoUrl: string | null;
  pdfUrl: string | null;
  videoStatus: 'generating' | 'ready' | 'error';
  pdfStatus: 'generating' | 'ready' | 'error';
}

// WebSocket Message Types
export interface WSMessage {
  type: 'agent_message' | 'status_update' | 'error';
  sessionId: string;
  message?: CourtMessage;
  status?: SessionStatus;
  error?: string;
}
