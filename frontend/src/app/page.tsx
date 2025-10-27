'use client';

import { useState, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import { useDropzone } from 'react-dropzone';
import { Scale, Brain, Video, FileText, Upload, Zap, Shield, X, AlertCircle, CheckCircle, Loader2 } from 'lucide-react';
import { uploadCaseDocument, pollStatus } from '@/lib/api';
import { validateFile, formatFileSize, getStatusText } from '@/lib/utils';
import type { UploadState } from '@/types';

export default function HomePage() {
  const router = useRouter();
  const [showUploadModal, setShowUploadModal] = useState(false);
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
          setUploadState(prev => ({ ...prev, uploadStatus: 'processing' }));
        } else if (status.status === 'DEBATE_IN_PROGRESS') {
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

  const openUploadModal = () => {
    setShowUploadModal(true);
    resetUpload();
  };

  const closeUploadModal = () => {
    if (uploadState.uploadStatus !== 'uploading' && uploadState.uploadStatus !== 'processing') {
      setShowUploadModal(false);
      resetUpload();
    }
  };

  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-br from-judicial-900 via-judicial-800 to-judicial-900 text-white">
        <div className="absolute inset-0 bg-[url('/grid.svg')] opacity-10"></div>
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24 sm:py-32">
          <div className="text-center">
            {/* Logo/Icon */}
            <div className="flex justify-center mb-8">
              <div className="relative">
                <Scale className="w-24 h-24 text-amber-400 animate-pulse" />
                <div className="absolute inset-0 bg-amber-400 blur-xl opacity-30"></div>
              </div>
            </div>

            {/* Project Name */}
            <h1 className="text-5xl sm:text-7xl font-bold font-legal mb-6 tracking-tight">
              LegalMind
            </h1>

            {/* Tagline */}
            <p className="text-xl sm:text-2xl text-judicial-200 mb-4 max-w-3xl mx-auto">
              AI-Powered Courtroom Simulation Platform
            </p>
            <p className="text-lg text-judicial-300 mb-12 max-w-2xl mx-auto">
              Experience realistic legal proceedings with multi-agent AI technology. 
              Upload your case, watch AI agents debate, and receive comprehensive analysis.
            </p>

            {/* CTA Button */}
            <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
              <button
                onClick={openUploadModal}
                className="group relative px-8 py-4 bg-amber-500 hover:bg-amber-600 text-judicial-900 font-bold text-lg rounded-lg shadow-xl transition-all duration-300 transform hover:scale-105 flex items-center space-x-3"
              >
                <Upload className="w-6 h-6" />
                <span>Try It Now</span>
                <span className="absolute inset-0 bg-white opacity-0 group-hover:opacity-20 rounded-lg transition-opacity"></span>
              </button>
              
              <button
                onClick={() => document.getElementById('how-it-works')?.scrollIntoView({ behavior: 'smooth' })}
                className="px-8 py-4 border-2 border-white/30 hover:border-white/60 text-white font-semibold text-lg rounded-lg transition-all duration-300 hover:bg-white/10"
              >
                Learn More
              </button>
            </div>

            {/* Stats */}
            <div className="mt-16 grid grid-cols-3 gap-8 max-w-3xl mx-auto">
              <div className="text-center">
                <div className="text-4xl font-bold text-amber-400 mb-2">AI</div>
                <div className="text-sm text-judicial-300">Multi-Agent System</div>
              </div>
              <div className="text-center">
                <div className="text-4xl font-bold text-amber-400 mb-2">Real-Time</div>
                <div className="text-sm text-judicial-300">Live Debate</div>
              </div>
              <div className="text-center">
                <div className="text-4xl font-bold text-amber-400 mb-2">Video</div>
                <div className="text-sm text-judicial-300">AI Generated</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-judicial-900 mb-4 font-legal">
              Powerful Features
            </h2>
            <p className="text-xl text-judicial-600 max-w-2xl mx-auto">
              Experience the future of legal education and case analysis
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {/* Feature 1 */}
            <div className="card-judicial group hover:shadow-2xl transition-all duration-300 hover:-translate-y-2">
              <div className="flex items-center justify-center w-16 h-16 bg-judicial-100 rounded-lg mb-4 group-hover:bg-judicial-200 transition-colors">
                <FileText className="w-8 h-8 text-judicial-700" />
              </div>
              <h3 className="text-xl font-bold text-judicial-900 mb-3">
                Document Analysis
              </h3>
              <p className="text-judicial-700">
                Advanced AI extracts facts, entities, charges, and evidence from your legal documents with high accuracy.
              </p>
            </div>

            {/* Feature 2 */}
            <div className="card-judicial group hover:shadow-2xl transition-all duration-300 hover:-translate-y-2">
              <div className="flex items-center justify-center w-16 h-16 bg-judicial-100 rounded-lg mb-4 group-hover:bg-judicial-200 transition-colors">
                <Brain className="w-8 h-8 text-judicial-700" />
              </div>
              <h3 className="text-xl font-bold text-judicial-900 mb-3">
                Multi-Agent AI
              </h3>
              <p className="text-judicial-700">
                Powered by Gemini 2.5, our AI agents take on roles of Judge, Prosecutor, Defense Attorney, and Witnesses.
              </p>
            </div>

            {/* Feature 3 */}
            <div className="card-judicial group hover:shadow-2xl transition-all duration-300 hover:-translate-y-2">
              <div className="flex items-center justify-center w-16 h-16 bg-judicial-100 rounded-lg mb-4 group-hover:bg-judicial-200 transition-colors">
                <Zap className="w-8 h-8 text-judicial-700" />
              </div>
              <h3 className="text-xl font-bold text-judicial-900 mb-3">
                Real-Time Debate
              </h3>
              <p className="text-judicial-700">
                Watch AI agents argue your case in real-time with sophisticated legal reasoning and argumentation.
              </p>
            </div>

            {/* Feature 4 */}
            <div className="card-judicial group hover:shadow-2xl transition-all duration-300 hover:-translate-y-2">
              <div className="flex items-center justify-center w-16 h-16 bg-judicial-100 rounded-lg mb-4 group-hover:bg-judicial-200 transition-colors">
                <Video className="w-8 h-8 text-judicial-700" />
              </div>
              <h3 className="text-xl font-bold text-judicial-900 mb-3">
                Video Generation
              </h3>
              <p className="text-judicial-700">
                Get a cinematic video of the courtroom proceedings generated using Google's Veo 3 technology.
              </p>
            </div>

            {/* Feature 5 */}
            <div className="card-judicial group hover:shadow-2xl transition-all duration-300 hover:-translate-y-2">
              <div className="flex items-center justify-center w-16 h-16 bg-judicial-100 rounded-lg mb-4 group-hover:bg-judicial-200 transition-colors">
                <FileText className="w-8 h-8 text-judicial-700" />
              </div>
              <h3 className="text-xl font-bold text-judicial-900 mb-3">
                Comprehensive Reports
              </h3>
              <p className="text-judicial-700">
                Receive detailed PDF reports with case summary, arguments, verdict, and legal analysis.
              </p>
            </div>

            {/* Feature 6 */}
            <div className="card-judicial group hover:shadow-2xl transition-all duration-300 hover:-translate-y-2">
              <div className="flex items-center justify-center w-16 h-16 bg-judicial-100 rounded-lg mb-4 group-hover:bg-judicial-200 transition-colors">
                <Shield className="w-8 h-8 text-judicial-700" />
              </div>
              <h3 className="text-xl font-bold text-judicial-900 mb-3">
                Secure & Private
              </h3>
              <p className="text-judicial-700">
                Your documents are encrypted and processed securely with PII redaction and data protection.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works Section */}
      <section id="how-it-works" className="py-20 bg-judicial-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-judicial-900 mb-4 font-legal">
              How It Works
            </h2>
            <p className="text-xl text-judicial-600 max-w-2xl mx-auto">
              Simple, fast, and powerful - from document to verdict in minutes
            </p>
          </div>

          <div className="relative">
            {/* Timeline Line */}
            <div className="hidden lg:block absolute left-1/2 transform -translate-x-1/2 h-full w-1 bg-judicial-300"></div>

            {/* Steps */}
            <div className="space-y-12">
              {/* Step 1 */}
              <div className="relative flex flex-col lg:flex-row items-center">
                <div className="lg:w-1/2 lg:pr-12 lg:text-right">
                  <div className="card-judicial">
                    <div className="text-6xl font-bold text-judicial-200 mb-2">01</div>
                    <h3 className="text-2xl font-bold text-judicial-900 mb-3">Upload Document</h3>
                    <p className="text-judicial-700">
                      Upload your legal case document (PDF, DOC, or DOCX). Our AI will parse and extract all relevant information.
                    </p>
                  </div>
                </div>
                <div className="hidden lg:flex absolute left-1/2 transform -translate-x-1/2 w-12 h-12 bg-amber-500 rounded-full items-center justify-center text-white font-bold shadow-lg z-10">
                  1
                </div>
                <div className="lg:w-1/2 lg:pl-12"></div>
              </div>

              {/* Step 2 */}
              <div className="relative flex flex-col lg:flex-row items-center">
                <div className="lg:w-1/2 lg:pr-12"></div>
                <div className="hidden lg:flex absolute left-1/2 transform -translate-x-1/2 w-12 h-12 bg-amber-500 rounded-full items-center justify-center text-white font-bold shadow-lg z-10">
                  2
                </div>
                <div className="lg:w-1/2 lg:pl-12">
                  <div className="card-judicial">
                    <div className="text-6xl font-bold text-judicial-200 mb-2">02</div>
                    <h3 className="text-2xl font-bold text-judicial-900 mb-3">AI Analysis</h3>
                    <p className="text-judicial-700">
                      Our multi-agent system analyzes the case, assigns roles, and prepares arguments based on legal precedents.
                    </p>
                  </div>
                </div>
              </div>

              {/* Step 3 */}
              <div className="relative flex flex-col lg:flex-row items-center">
                <div className="lg:w-1/2 lg:pr-12 lg:text-right">
                  <div className="card-judicial">
                    <div className="text-6xl font-bold text-judicial-200 mb-2">03</div>
                    <h3 className="text-2xl font-bold text-judicial-900 mb-3">Live Courtroom</h3>
                    <p className="text-judicial-700">
                      Watch the AI agents debate your case in real-time. See opening statements, arguments, and cross-examinations.
                    </p>
                  </div>
                </div>
                <div className="hidden lg:flex absolute left-1/2 transform -translate-x-1/2 w-12 h-12 bg-amber-500 rounded-full items-center justify-center text-white font-bold shadow-lg z-10">
                  3
                </div>
                <div className="lg:w-1/2 lg:pl-12"></div>
              </div>

              {/* Step 4 */}
              <div className="relative flex flex-col lg:flex-row items-center">
                <div className="lg:w-1/2 lg:pr-12"></div>
                <div className="hidden lg:flex absolute left-1/2 transform -translate-x-1/2 w-12 h-12 bg-amber-500 rounded-full items-center justify-center text-white font-bold shadow-lg z-10">
                  4
                </div>
                <div className="lg:w-1/2 lg:pl-12">
                  <div className="card-judicial">
                    <div className="text-6xl font-bold text-judicial-200 mb-2">04</div>
                    <h3 className="text-2xl font-bold text-judicial-900 mb-3">Get Results</h3>
                    <p className="text-judicial-700">
                      Receive a comprehensive video and PDF report with the verdict, legal analysis, and key insights.
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-gradient-to-r from-judicial-900 to-judicial-800 text-white">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-4xl font-bold mb-6 font-legal">
            Ready to Experience AI-Powered Justice?
          </h2>
          <p className="text-xl text-judicial-200 mb-8">
            Upload your case document and watch AI agents bring your courtroom to life
          </p>
          <button
            onClick={openUploadModal}
            className="px-10 py-5 bg-amber-500 hover:bg-amber-600 text-judicial-900 font-bold text-xl rounded-lg shadow-xl transition-all duration-300 transform hover:scale-105 inline-flex items-center space-x-3"
          >
            <Upload className="w-6 h-6" />
            <span>Start Your Trial</span>
          </button>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-judicial-950 text-judicial-300 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <p className="text-sm">
            © 2025 LegalMind. Powered by Google Gemini 2.5, Veo 3, and Imagen 4.
          </p>
          <p className="text-xs mt-2 text-judicial-400">
            For educational and demonstration purposes only.
          </p>
        </div>
      </footer>

      {/* Upload Modal */}
      {showUploadModal && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4 animate-fadeIn">
          <div className="bg-white rounded-2xl shadow-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto animate-slideUp">
            {/* Modal Header */}
            <div className="sticky top-0 bg-white border-b border-judicial-200 px-6 py-4 flex items-center justify-between rounded-t-2xl">
              <h2 className="text-2xl font-bold text-judicial-900 font-legal">Upload Case Document</h2>
              {uploadState.uploadStatus !== 'uploading' && uploadState.uploadStatus !== 'processing' && (
                <button
                  onClick={closeUploadModal}
                  className="p-2 hover:bg-judicial-100 rounded-lg transition-colors"
                >
                  <X className="w-6 h-6 text-judicial-600" />
                </button>
              )}
            </div>

            {/* Modal Content */}
            <div className="p-6">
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
          </div>
        </div>
      )}
    </div>
  );
}
