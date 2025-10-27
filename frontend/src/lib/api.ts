import axios, { AxiosError } from 'axios';
import type { UploadResponse, StatusResponse, ResultsResponse } from '@/types';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_URL,
  timeout: 90000, // 90 seconds to account for parsing (21s) + role assignment + buffer
  headers: {
    'Content-Type': 'application/json',
  },
});

// Error handler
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

// Upload case document
export const uploadCaseDocument = async (file: File): Promise<UploadResponse> => {
  try {
    const formData = new FormData();
    formData.append('file', file);

    const response = await apiClient.post<UploadResponse>('/api/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });

    return response.data;
  } catch (error) {
    return handleApiError(error);
  }
};

// Get session status
export const getSessionStatus = async (sessionId: string): Promise<StatusResponse> => {
  try {
    const response = await apiClient.get<StatusResponse>(`/api/status/${sessionId}`);
    return response.data;
  } catch (error) {
    return handleApiError(error);
  }
};

// Get results (video and PDF URLs)
export const getResults = async (sessionId: string): Promise<ResultsResponse> => {
  try {
    const response = await apiClient.get<ResultsResponse>(`/api/results/${sessionId}`);
    return response.data;
  } catch (error) {
    return handleApiError(error);
  }
};

// Trigger video and report generation
export const triggerOutputs = async (sessionId: string): Promise<void> => {
  try {
    await apiClient.post(`/api/trigger-outputs/${sessionId}`);
  } catch (error) {
    // Don't throw error if already triggered
    if (axios.isAxiosError(error) && error.response?.status === 400) {
      console.log('Outputs already triggered');
      return;
    }
    return handleApiError(error);
  }
};

// Poll status with interval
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

// Poll results with interval (for video/PDF generation progress)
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

  // Return cleanup function
  return () => clearInterval(intervalId);
};

export default apiClient;
