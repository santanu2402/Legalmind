import React from 'react';
import { Scale, Gavel } from 'lucide-react';
import type { CourtMessage } from '@/types';
import { 
  getAgentRoleDisplay, 
  getAgentRoleColor, 
  getEmotionIcon,
  formatDate 
} from '@/lib/utils';

interface MessageBubbleProps {
  message: CourtMessage;
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const roleColor = getAgentRoleColor(message.agentRole);
  const emotionIcon = getEmotionIcon(message.emotion);
  const roleDisplay = getAgentRoleDisplay(message.agentRole);

  // Get background and text colors for role badge
  const getRoleBadgeStyle = (role: string) => {
    const styleMap: Record<string, { bg: string; text: string }> = {
      judge: { bg: '#1e293b', text: '#ffffff' },
      prosecutor: { bg: '#b91c1c', text: '#ffffff' },
      defense: { bg: '#1d4ed8', text: '#ffffff' },
      witness: { bg: '#16a34a', text: '#ffffff' },
      investigator: { bg: '#9333ea', text: '#ffffff' },
      accused: { bg: '#4b5563', text: '#ffffff' },
      medical_expert: { bg: '#0d9488', text: '#ffffff' },
      victim: { bg: '#ea580c', text: '#ffffff' },
    };
    return styleMap[role] || { bg: '#6b7280', text: '#ffffff' };
  };

  const badgeStyle = getRoleBadgeStyle(message.agentRole);

  return (
    <div className="message-bubble bg-gradient-to-br from-white to-judicial-50">
      {/* Agent Header */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center space-x-3">
          {/* Role Badge */}
          <div 
            className="px-4 py-2 rounded-full text-sm font-bold flex items-center space-x-2 shadow-md"
            style={{ backgroundColor: badgeStyle.bg, color: badgeStyle.text }}
          >
            {message.agentRole === 'judge' && <Gavel className="w-5 h-5" />}
            {message.agentRole !== 'judge' && <Scale className="w-5 h-5" />}
            <span className="uppercase tracking-wide">{roleDisplay}</span>
          </div>
          
          {/* Agent Name */}
          <span className="font-bold text-lg text-judicial-900">{message.agentName}</span>
        </div>

        {/* Emotion Indicator */}
        <div className="flex items-center space-x-3">
          <span className="text-3xl" title={message.emotion}>
            {emotionIcon}
          </span>
          <span className="text-xs text-judicial-600 font-medium">
            {formatDate(message.timestamp)}
          </span>
        </div>
      </div>

      {/* Message Content */}
      <div className="bg-white rounded-xl p-5 border-2 border-judicial-200 shadow-inner">
        <p className="text-judicial-900 leading-relaxed whitespace-pre-wrap text-base">
          {message.content}
        </p>

        {/* Tone Indicator */}
        <div className="mt-3 flex items-center space-x-2">
          <span className="text-xs text-judicial-600 font-medium">
            Tone: <span className="capitalize">{message.tone}</span>
          </span>
        </div>

        {/* Legal Citations */}
        {message.legalCitations && message.legalCitations.length > 0 && (
          <div className="mt-4 pt-4 border-t border-judicial-200">
            <p className="text-xs font-semibold text-judicial-700 mb-2">Legal Citations:</p>
            <div className="space-y-2">
              {message.legalCitations.map((citation, index) => (
                <div key={index} className="bg-judicial-50 rounded p-2">
                  <p className="text-xs font-mono text-judicial-900">
                    {citation.jurisdiction.toUpperCase()} - {citation.section}
                  </p>
                  <p className="text-xs text-judicial-700 mt-1">
                    {citation.description}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* References */}
        {message.references && message.references.length > 0 && (
          <div className="mt-3">
            <p className="text-xs text-judicial-600">
              References: {message.references.join(', ')}
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
