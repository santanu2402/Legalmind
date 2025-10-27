import type { WSMessage, CourtMessage } from '@/types';

// Use agent-orchestrator for WebSocket, not api-gateway
const WS_BASE_URL = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8003';

export class CourtroomWebSocket {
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

  connect() {
    if (this.ws?.readyState === WebSocket.OPEN) {
      console.log('WebSocket already connected');
      return;
    }

    // Build WebSocket URL - connect directly to agent-orchestrator
    const wsUrl = `${WS_BASE_URL}/courtroom/${this.sessionId}`;
    console.log('Connecting to WebSocket:', wsUrl);

    try {
      this.ws = new WebSocket(wsUrl);

      this.ws.onopen = () => {
        console.log('WebSocket connected');
        this.reconnectAttempts = 0;
        if (this.reconnectTimeout) {
          clearTimeout(this.reconnectTimeout);
          this.reconnectTimeout = null;
        }
      };

      this.ws.onmessage = (event) => {
        try {
          const data: WSMessage = JSON.parse(event.data);
          this.handleMessage(data);
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };

      this.ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        this.reconnectAttempts++;
        
        if (this.reconnectAttempts >= this.maxReconnectAttempts) {
          this.onErrorCallback?.('Failed to connect to courtroom. Please refresh the page.');
        }
      };

      this.ws.onclose = (event) => {
        console.log('WebSocket disconnected:', event.code, event.reason);
        
        // Attempt to reconnect if not intentionally closed
        if (event.code !== 1000 && this.reconnectAttempts < this.maxReconnectAttempts) {
          const delay = Math.min(1000 * Math.pow(2, this.reconnectAttempts), 5000);
          console.log(`Reconnecting in ${delay}ms...`);
          
          this.reconnectTimeout = setTimeout(() => {
            this.reconnectAttempts++;
            this.connect();
          }, delay);
        }
      };
    } catch (error) {
      console.error('Error creating WebSocket:', error);
      this.onErrorCallback?.('Failed to establish WebSocket connection');
    }
  }

  private handleMessage(data: WSMessage) {
    console.log('WebSocket message received:', data);

    switch (data.type) {
      case 'agent_message':
        if (data.message) {
          this.onMessageCallback?.(data.message);
        }
        break;
      case 'status_update':
        if (data.status) {
          this.onStatusCallback?.(data.status);
        }
        break;
      case 'error':
        if (data.error) {
          this.onErrorCallback?.(data.error);
        }
        break;
      default:
        console.warn('Unknown message type:', data.type);
    }
  }

  onMessage(callback: (message: CourtMessage) => void) {
    this.onMessageCallback = callback;
  }

  onStatus(callback: (status: string) => void) {
    this.onStatusCallback = callback;
  }

  onError(callback: (error: string) => void) {
    this.onErrorCallback = callback;
  }

  disconnect() {
    if (this.reconnectTimeout) {
      clearTimeout(this.reconnectTimeout);
      this.reconnectTimeout = null;
    }

    if (this.ws) {
      // Close with code 1000 (normal closure) to prevent reconnection
      this.ws.close(1000, 'Client disconnecting');
      this.ws = null;
    }
  }

  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN;
  }

  send(data: any) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data));
    } else {
      console.warn('WebSocket not connected, cannot send message');
    }
  }
}

export default CourtroomWebSocket;
