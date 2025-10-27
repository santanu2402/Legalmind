'use client';

import { useState, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, AlertCircle, CheckCircle, Loader2, ArrowLeft } from 'lucide-react';
import { uploadCaseDocument, pollStatus } from '@/lib/api';
import { validateFile, formatFileSize, getStatusText } from '@/lib/utils';
import type { UploadState } from '@/types';

export default function UploadPage() {
  const router = useRouter();
  const [uploadState, setUploadState] = useState<UploadState>({
    file: null,
    sessionId: null,
    uploadStatus: 'idle',
    errorMessage: null,
  });

  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length === 0) return;

    const file = acceptedFiles[0];
    const validation = validateFile(file);

    if (!validation.valid) {
      setUploadState({
        file: null,
        sessionId: null,
        uploadStatus: 'error',
        errorMessage: validation.error || 'Invalid file',
      });
      return;
    }

    setUploadState({
      file,
      sessionId: null,
      uploadStatus: 'idle',
      errorMessage: null,
    });
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/msword': ['.doc'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024, // 10MB
  });

  const handleUpload = async () => {
    if (!uploadState.file) return;

    setUploadState(prev => ({ ...prev, uploadStatus: 'uploading', errorMessage: null }));

    try {
      const response = await uploadCaseDocument(uploadState.file);
      
      setUploadState(prev => ({
        ...prev,
        sessionId: response.sessionId,
        uploadStatus: 'processing',
      }));

      // Start polling for status
      const cleanup = pollStatus(response.sessionId, (status) => {
        if (status.status === 'PARSING' || status.status === 'ROLE_ASSIGNMENT') {
          // Still processing
          setUploadState(prev => ({ ...prev, uploadStatus: 'processing' }));
        } else if (status.status === 'DEBATE_IN_PROGRESS') {
          // Parsing complete, redirect to chat
          cleanup();
          router.push(`/chat/${response.sessionId}`);
        } else if (status.status === 'ERROR') {
          cleanup();
          setUploadState(prev => ({
            ...prev,
            uploadStatus: 'error',
            errorMessage: status.message || 'An error occurred during processing',
          }));
        }
      });

      // Cleanup on unmount
      return () => cleanup();
    } catch (error) {
      setUploadState(prev => ({
        ...prev,
        uploadStatus: 'error',
        errorMessage: error instanceof Error ? error.message : 'Upload failed',
      }));
    }
  };

  const resetUpload = () => {
    setUploadState({
      file: null,
      sessionId: null,
      uploadStatus: 'idle',
      errorMessage: null,
    });
  };

  return (
    <div className="max-w-4xl mx-auto">
      {/* Back Button */}
      <button
        onClick={() => router.push('/')}
        className="mb-6 flex items-center space-x-2 text-judicial-700 hover:text-judicial-900 transition-colors"
      >
        <ArrowLeft className="w-5 h-5" />
        <span>Back to Home</span>
      </button>

      {/* Hero Section */}
      <div className="text-center mb-12 fade-in">
        <div className="flex justify-center mb-4">
          <span className="text-8xl gavel-animate">⚖️</span>
        </div>
        <h2 className="text-4xl font-bold text-judicial-900 mb-4 font-legal">
          Upload Your Case
        </h2>
        <p className="text-lg text-judicial-700 max-w-2xl mx-auto">
          Upload your legal case document to begin an immersive AI-powered courtroom simulation.
          Our multi-agent system will analyze the case, assign roles, and conduct a realistic trial.
        </p>
      </div>

      {/* Upload Card */}
      <div className="card-judicial fade-in">
        {uploadState.uploadStatus === 'idle' || uploadState.uploadStatus === 'error' ? (
          <>
            {/* Dropzone */}
            <div
              {...getRootProps()}
              className={`
                border-3 border-dashed rounded-lg p-12 text-center cursor-pointer
                transition-all duration-200
                ${isDragActive 
                  ? 'border-judicial-600 bg-judicial-100' 
                  : 'border-judicial-300 hover:border-judicial-500 hover:bg-judicial-50'
                }
                ${uploadState.file ? 'bg-judicial-50' : ''}
              `}
            >
              <input {...getInputProps()} />
              
              {uploadState.file ? (
                <div className="space-y-4">
                  <FileText className="w-16 h-16 mx-auto text-judicial-600" />
                  <div>
                    <p className="text-lg font-semibold text-judicial-900">
                      {uploadState.file.name}
                    </p>
                    <p className="text-sm text-judicial-600">
                      {formatFileSize(uploadState.file.size)}
                    </p>
                  </div>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      resetUpload();
                    }}
                    className="text-sm text-judicial-600 hover:text-judicial-800 underline"
                  >
                    Choose a different file
                  </button>
                </div>
              ) : (
                <div className="space-y-4">
                  <Upload className="w-16 h-16 mx-auto text-judicial-400" />
                  <div>
                    <p className="text-lg font-semibold text-judicial-900">
                      {isDragActive ? 'Drop your case document here' : 'Drag & drop your case document'}
                    </p>
                    <p className="text-sm text-judicial-600 mt-2">
                      or click to browse
                    </p>
                  </div>
                  <p className="text-xs text-judicial-500">
                    Supported formats: PDF, DOC, DOCX (Max 10MB)
                  </p>
                </div>
              )}
            </div>

            {/* Error Message */}
            {uploadState.errorMessage && (
              <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg flex items-start space-x-3">
                <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
                <div>
                  <p className="text-sm font-semibold text-red-900">Upload Error</p>
                  <p className="text-sm text-red-700">{uploadState.errorMessage}</p>
                </div>
              </div>
            )}

            {/* Upload Button */}
            {uploadState.file && (
              <div className="mt-6 flex justify-center">
                <button
                  onClick={handleUpload}
                  disabled={!uploadState.file}
                  className="btn-judicial flex items-center space-x-2"
                >
                  <Upload className="w-5 h-5" />
                  <span>Begin Courtroom Simulation</span>
                </button>
              </div>
            )}
          </>
        ) : (
          /* Processing State */
          <div className="text-center py-12 space-y-6">
            <div className="flex justify-center">
              <Loader2 className="w-16 h-16 text-judicial-600 animate-spin" />
            </div>
            
            <div>
              <h3 className="text-2xl font-bold text-judicial-900 mb-2">
                {uploadState.uploadStatus === 'uploading' ? 'Uploading Document...' : 'Processing Case...'}
              </h3>
              <p className="text-judicial-700">
                {getStatusText(uploadState.uploadStatus === 'uploading' ? 'CREATED' : 'PARSING')}
              </p>
            </div>

            {uploadState.sessionId && (
              <div className="bg-judicial-100 rounded-lg p-4 inline-block">
                <p className="text-xs text-judicial-600 mb-1">Session ID</p>
                <p className="text-sm font-mono text-judicial-900 font-semibold">
                  {uploadState.sessionId}
                </p>
              </div>
            )}

            <div className="flex items-center justify-center space-x-2 text-sm text-judicial-600">
              <CheckCircle className="w-4 h-4" />
              <span>Document uploaded successfully</span>
            </div>

            <p className="text-sm text-judicial-600 max-w-md mx-auto">
              Our AI agents are analyzing your case document, extracting key information, 
              and preparing the courtroom. You'll be redirected to the live debate shortly.
            </p>
          </div>
        )}
      </div>

      {/* Info Cards */}
      <div className="grid md:grid-cols-3 gap-6 mt-12">
        <div className="card-judicial text-center">
          <div className="text-4xl mb-3">📄</div>
          <h3 className="font-bold text-judicial-900 mb-2">Document Analysis</h3>
          <p className="text-sm text-judicial-700">
            AI extracts facts, entities, charges, and evidence from your case document
          </p>
        </div>
        
        <div className="card-judicial text-center">
          <div className="text-4xl mb-3">👥</div>
          <h3 className="font-bold text-judicial-900 mb-2">Dynamic Roles</h3>
          <p className="text-sm text-judicial-700">
            Agents are assigned as Judge, Prosecutor, Defense, Witnesses, and more
          </p>
        </div>
        
        <div className="card-judicial text-center">
          <div className="text-4xl mb-3">⚖️</div>
          <h3 className="font-bold text-judicial-900 mb-2">Live Debate</h3>
          <p className="text-sm text-judicial-700">
            Watch AI agents argue the case in real-time with legal reasoning
          </p>
        </div>
      </div>
    </div>
  );
}
