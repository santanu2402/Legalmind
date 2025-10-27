'use client';

import { useState, useEffect, useRef, useCallback } from 'react';
import { useRouter, useParams } from 'next/navigation';
import { Volume2, VolumeX, Loader2, AlertCircle } from 'lucide-react';
import MessageBubble from '@/components/MessageBubble';
import StageProgress from '@/components/StageProgress';
import CourtroomWebSocket from '@/lib/websocket-native';
import { getSessionStatus } from '@/lib/api';
import type { ChatState, CourtMessage } from '@/types';

export default function ChatPage() {
  const router = useRouter();
  const params = useParams();
  const sessionId = params.sessionId as string;
  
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
  const [isLoading, setIsLoading] = useState(true);
  const [isSpeaking, setIsSpeaking] = useState(false);
  
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const wsRef = useRef<CourtroomWebSocket | null>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const speechSynthesisRef = useRef<SpeechSynthesis | null>(null);

  // Auto-scroll to bottom
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [chatState.messages]);

  // Initialize speech synthesis
  useEffect(() => {
    if (typeof window !== 'undefined') {
      speechSynthesisRef.current = window.speechSynthesis;
    }
    
    return () => {
      if (speechSynthesisRef.current) {
        speechSynthesisRef.current.cancel();
      }
    };
  }, []);

  // Text-to-speech for new messages
  useEffect(() => {
    if (!ttsEnabled || !speechSynthesisRef.current || chatState.messages.length === 0) {
      return;
    }

    const lastMessage = chatState.messages[chatState.messages.length - 1];
    
    // Speak the last message
    const utterance = new SpeechSynthesisUtterance(lastMessage.content);
    
    // Set voice characteristics based on agent role
    const voices = speechSynthesisRef.current.getVoices();
    if (voices.length > 0) {
      // Try to find appropriate voice for the role
      if (lastMessage.agentRole === 'judge') {
        utterance.pitch = 0.8;
        utterance.rate = 0.9;
        utterance.volume = 1.0;
      } else if (lastMessage.agentRole === 'prosecutor') {
        utterance.pitch = 1.0;
        utterance.rate = 1.0;
        utterance.volume = 1.0;
      } else if (lastMessage.agentRole === 'defense') {
        utterance.pitch = 1.1;
        utterance.rate = 1.0;
        utterance.volume = 1.0;
      } else {
        utterance.pitch = 1.0;
        utterance.rate = 0.95;
        utterance.volume = 0.9;
      }
    }

    utterance.onstart = () => setIsSpeaking(true);
    utterance.onend = () => setIsSpeaking(false);
    utterance.onerror = () => setIsSpeaking(false);

    speechSynthesisRef.current.cancel(); // Cancel any ongoing speech
    speechSynthesisRef.current.speak(utterance);

  }, [chatState.messages, ttsEnabled]);

  // Play ambient sound
  useEffect(() => {
    if (soundEnabled && typeof window !== 'undefined') {
      // In a real implementation, you would load an actual courtroom ambient sound file
      // For now, we'll just create a reference
      audioRef.current = new Audio('/sounds/courtroom-ambient.mp3');
      audioRef.current.loop = true;
      audioRef.current.volume = 0.3;
      audioRef.current.play().catch(() => {
        // Autoplay might be blocked
        console.log('Autoplay blocked');
      });
    }

    return () => {
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current = null;
      }
    };
  }, [soundEnabled]);

  // Initialize WebSocket connection
  useEffect(() => {
    const initializeChat = async () => {
      try {
        // First, check session status
        const status = await getSessionStatus(sessionId);
        
        if (status.status === 'ERROR') {
          setError('An error occurred during case processing');
          setIsLoading(false);
          return;
        }

        if (status.status === 'COMPLETED' || status.status === 'GENERATING_OUTPUTS') {
          // Redirect to results page
          router.push(`/results/${sessionId}`);
          return;
        }

        // Initialize WebSocket
        const ws = new CourtroomWebSocket(sessionId);
        wsRef.current = ws;

        ws.onMessage((message: CourtMessage) => {
          setChatState(prev => ({
            ...prev,
            messages: [...prev.messages, message],
            activeAgent: message.agentId,
            currentStage: message.stage,
            isComplete: message.stage === 'verdict' ? true : prev.isComplete,
          }));
        });

        ws.onStatus((status: string) => {
          if (status === 'VERDICT_ANNOUNCED') {
            setChatState(prev => ({ 
              ...prev, 
              isComplete: true,
              currentStage: 'verdict' // Set to verdict to show all stages complete
            }));
          }
        });

        ws.onError((error: string) => {
          setError(error);
        });

        ws.connect();
        setIsConnected(true);
        setIsLoading(false);

      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to initialize chat');
        setIsLoading(false);
      }
    };

    initializeChat();

    // Cleanup
    return () => {
      if (wsRef.current) {
        wsRef.current.disconnect();
      }
    };
  }, [sessionId, router]);

  const toggleSound = () => {
    setSoundEnabled(prev => !prev);
    if (audioRef.current) {
      if (soundEnabled) {
        audioRef.current.pause();
      } else {
        audioRef.current.play().catch(() => {});
      }
    }
  };

  const toggleTTS = () => {
    setTtsEnabled(prev => !prev);
    if (speechSynthesisRef.current && !ttsEnabled) {
      speechSynthesisRef.current.cancel();
      setIsSpeaking(false);
    }
  };

  if (isLoading) {
    return (
      <div className="max-w-6xl mx-auto">
        <div className="card-judicial text-center py-12">
          <Loader2 className="w-16 h-16 mx-auto text-judicial-600 animate-spin mb-4" />
          <h2 className="text-2xl font-bold text-judicial-900 mb-2">
            Preparing Courtroom...
          </h2>
          <p className="text-judicial-700">
            Agents are taking their positions. The trial will begin shortly.
          </p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-6xl mx-auto">
        <div className="card-judicial">
          <div className="flex items-start space-x-4">
            <AlertCircle className="w-8 h-8 text-red-600 flex-shrink-0" />
            <div>
              <h2 className="text-2xl font-bold text-red-900 mb-2">Error</h2>
              <p className="text-red-700">{error}</p>
              <button
                onClick={() => router.push('/')}
                className="btn-judicial mt-4"
              >
                Return to Upload
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto">
      {/* Header */}
      <div className="bg-judicial-900 text-white rounded-lg shadow-lg p-6 mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold font-legal mb-2">Live Courtroom Debate</h1>
            <p className="text-judicial-200">Session: {sessionId}</p>
          </div>
          
          <div className="flex items-center space-x-4">
            {/* Connection Status */}
            <div className="flex items-center space-x-2">
              <div className={`w-3 h-3 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`} />
              <span className="text-sm">{isConnected ? 'Connected' : 'Disconnected'}</span>
            </div>

            {/* Text-to-Speech Toggle */}
            <button
              onClick={toggleTTS}
              className={`px-4 py-2 rounded-lg transition-colors font-semibold ${
                ttsEnabled 
                  ? 'bg-green-600 hover:bg-green-700 text-white' 
                  : 'bg-judicial-700 hover:bg-judicial-600 text-white'
              }`}
              title={ttsEnabled ? 'Disable voice narration' : 'Enable voice narration'}
            >
              {ttsEnabled ? '🔊 Voice ON' : '🔇 Voice OFF'}
            </button>

            {/* Sound Toggle */}
            <button
              onClick={toggleSound}
              className="p-2 hover:bg-judicial-800 rounded-lg transition-colors"
              title={soundEnabled ? 'Mute ambient sound' : 'Enable ambient sound'}
            >
              {soundEnabled ? (
                <Volume2 className="w-6 h-6" />
              ) : (
                <VolumeX className="w-6 h-6" />
              )}
            </button>
          </div>
        </div>
      </div>

      {/* Stage Progress */}
      <StageProgress currentStage={chatState.currentStage} />

      {/* Messages Container */}
      <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
        <div className="h-[600px] overflow-y-auto custom-scrollbar pr-4">
          {chatState.messages.length === 0 ? (
            <div className="flex items-center justify-center h-full text-judicial-600">
              <div className="text-center">
                <Loader2 className="w-12 h-12 mx-auto animate-spin mb-4" />
                <p>Waiting for courtroom proceedings to begin...</p>
              </div>
            </div>
          ) : (
            <>
              {chatState.messages.map((message) => (
                <MessageBubble key={message.id} message={message} />
              ))}
              <div ref={messagesEndRef} />
            </>
          )}
        </div>
      </div>

      {/* Verdict Announcement */}
      {chatState.isComplete && (
        <div className="bg-green-50 border-2 border-green-600 rounded-lg p-6 text-center fade-in">
          <h3 className="text-2xl font-bold text-green-900 mb-2">
            ⚖️ Verdict Announced
          </h3>
          <p className="text-green-700 mb-4">
            The Judge has delivered the final verdict. Video and report generation is in progress.
          </p>
          <button
            onClick={() => router.push(`/results/${sessionId}`)}
            className="btn-judicial text-lg px-8 py-3"
          >
            View Results & Download Report
          </button>
        </div>
      )}

      {/* Active Agent Indicator */}
      {isSpeaking && ttsEnabled && (
        <div className="fixed bottom-6 right-6 bg-green-600 text-white px-6 py-3 rounded-full shadow-lg flex items-center space-x-3 fade-in animate-pulse">
          <Volume2 className="w-5 h-5" />
          <span className="font-semibold">Agent speaking...</span>
        </div>
      )}
    </div>
  );
}
