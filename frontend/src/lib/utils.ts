import { type ClassValue, clsx } from 'clsx';

// Utility for merging Tailwind classes
export function cn(...inputs: ClassValue[]) {
  return clsx(inputs);
}

// File validation
export const validateFile = (file: File): { valid: boolean; error?: string } => {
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
      error: 'File size exceeds 10MB limit. Please upload a smaller file.',
    };
  }

  return { valid: true };
};

// Format file size
export const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 Bytes';
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
};

// Format date
export const formatDate = (date: Date | string): string => {
  const d = typeof date === 'string' ? new Date(date) : date;
  return d.toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
};

// Get status display text
export const getStatusText = (status: string): string => {
  const statusMap: Record<string, string> = {
    CREATED: 'Initializing...',
    PARSING: 'Analyzing case document...',
    ROLE_ASSIGNMENT: 'Assigning courtroom roles...',
    DEBATE_IN_PROGRESS: 'Courtroom debate in progress...',
    VERDICT_ANNOUNCED: 'Verdict announced',
    GENERATING_OUTPUTS: 'Generating video and report...',
    COMPLETED: 'Simulation complete',
    ERROR: 'An error occurred',
  };
  return statusMap[status] || status;
};

// Get stage display text
export const getStageText = (stage: string): string => {
  const stageMap: Record<string, string> = {
    opening: 'Opening Statements',
    examination: 'Witness Examination',
    cross: 'Cross-Examination',
    closing: 'Closing Arguments',
    verdict: 'Verdict Announcement',
  };
  return stageMap[stage] || stage;
};

// Get agent role display name
export const getAgentRoleDisplay = (role: string): string => {
  const roleMap: Record<string, string> = {
    judge: 'Judge',
    prosecutor: 'Prosecutor',
    defense: 'Defense Attorney',
    witness: 'Witness',
    investigator: 'Investigator',
    accused: 'Accused',
    medical_expert: 'Medical Expert',
    victim: 'Victim',
  };
  return roleMap[role] || role;
};

// Get agent role color
export const getAgentRoleColor = (role: string): string => {
  const colorMap: Record<string, string> = {
    judge: 'bg-judicial-800 text-white',
    prosecutor: 'bg-red-700 text-white',
    defense: 'bg-blue-700 text-white',
    witness: 'bg-green-600 text-white',
    investigator: 'bg-purple-600 text-white',
    accused: 'bg-gray-600 text-white',
    medical_expert: 'bg-teal-600 text-white',
    victim: 'bg-orange-600 text-white',
  };
  return colorMap[role] || 'bg-gray-500 text-white';
};

// Get emotion icon
export const getEmotionIcon = (emotion: string): string => {
  const iconMap: Record<string, string> = {
    confident: '😤',
    concerned: '😟',
    angry: '😠',
    calm: '😌',
    solemn: '😔',
  };
  return iconMap[emotion] || '😐';
};
