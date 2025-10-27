'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { Download, FileText, Video, Loader2, AlertCircle, CheckCircle, Home } from 'lucide-react';
import { getResults, triggerOutputs, pollResults } from '@/lib/api';
import type { ResultsState } from '@/types';

export default function ResultsPage() {
  const params = useParams();
  const router = useRouter();
  const sessionId = params.sessionId as string;

  const [resultsState, setResultsState] = useState<ResultsState>({
    sessionId,
    videoUrl: null,
    pdfUrl: null,
    videoStatus: 'generating',
    pdfStatus: 'generating',
    videoProgress: 0,
    pdfProgress: 0,
  });

  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchResults = async () => {
      try {
        // First, trigger output generation if not already started
        try {
          await triggerOutputs(sessionId);
          console.log('Output generation triggered');
        } catch (err) {
          console.log('Outputs already triggered or error:', err);
        }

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

        setIsLoading(false);

        // If still generating, poll for real-time updates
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
        setError(err instanceof Error ? err.message : 'Failed to load results');
        setIsLoading(false);
      }
    };

    fetchResults();
  }, [sessionId]);

  const handleDownload = (url: string, filename: string) => {
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  if (isLoading) {
    return (
      <div className="max-w-6xl mx-auto">
        <div className="card-judicial text-center py-12">
          <Loader2 className="w-16 h-16 mx-auto text-judicial-600 animate-spin mb-4" />
          <h2 className="text-2xl font-bold text-judicial-900 mb-2">
            Loading Results...
          </h2>
          <p className="text-judicial-700">
            Fetching your courtroom simulation deliverables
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
              <p className="text-red-700 mb-4">{error}</p>
              <button
                onClick={() => router.push('/')}
                className="btn-judicial"
              >
                Return to Home
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto">
      {/* Header */}
      <div className="bg-judicial-900 text-white rounded-lg shadow-lg p-6 mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold font-legal mb-2">Simulation Complete</h1>
            <p className="text-judicial-200">Session: {sessionId}</p>
          </div>
          
          <button
            onClick={() => router.push('/')}
            className="flex items-center space-x-2 px-4 py-2 bg-judicial-700 hover:bg-judicial-600 rounded-lg transition-colors"
          >
            <Home className="w-5 h-5" />
            <span>New Simulation</span>
          </button>
        </div>
      </div>

      {/* Success Message */}
      {resultsState.videoStatus === 'ready' && resultsState.pdfStatus === 'ready' && (
        <div className="bg-green-50 border-2 border-green-600 rounded-lg p-6 mb-6 flex items-center space-x-4 fade-in">
          <CheckCircle className="w-8 h-8 text-green-600 flex-shrink-0" />
          <div>
            <h3 className="text-lg font-bold text-green-900">All Deliverables Ready!</h3>
            <p className="text-green-700">
              Your courtroom simulation video and case summary report are ready for viewing and download.
            </p>
          </div>
        </div>
      )}

      {/* Video Section */}
      <div className="card-judicial mb-6">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-3">
            <Video className="w-6 h-6 text-judicial-800" />
            <h2 className="text-2xl font-bold text-judicial-900">Courtroom Replay Video</h2>
          </div>
          
          {resultsState.videoStatus === 'ready' && resultsState.videoUrl && (
            <button
              onClick={() => handleDownload(resultsState.videoUrl!, `legalmind-${sessionId}.mp4`)}
              className="btn-judicial-outline flex items-center space-x-2"
            >
              <Download className="w-5 h-5" />
              <span>Download Video</span>
            </button>
          )}
        </div>

        {resultsState.videoStatus === 'generating' && (
          <div className="bg-judicial-50 rounded-lg p-8 text-center">
            <Loader2 className="w-12 h-12 mx-auto text-judicial-600 animate-spin mb-4" />
            <h3 className="text-lg font-semibold text-judicial-900 mb-2">
              Generating Cinematic Video...
            </h3>
            <p className="text-judicial-700 mb-4">
              Creating animated courtroom replay with character emotions and plot development
            </p>
            <div className="max-w-md mx-auto">
              <div className="bg-judicial-200 rounded-full h-2 overflow-hidden">
                <div
                  className="bg-judicial-600 h-full transition-all duration-500"
                  style={{ width: `${resultsState.videoProgress}%` }}
                />
              </div>
              <p className="text-sm text-judicial-600 mt-2">
                {resultsState.videoProgress}% complete
              </p>
            </div>
          </div>
        )}

        {resultsState.videoStatus === 'ready' && resultsState.videoUrl && (
          <div className="bg-black rounded-lg overflow-hidden">
            <video
              controls
              className="w-full"
              poster="/images/courtroom-poster.jpg"
            >
              <source src={resultsState.videoUrl} type="video/mp4" />
              Your browser does not support the video tag.
            </video>
          </div>
        )}

        {resultsState.videoStatus === 'error' && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-6 flex items-start space-x-3">
            <AlertCircle className="w-6 h-6 text-red-600 flex-shrink-0" />
            <div>
              <h3 className="font-semibold text-red-900 mb-1">Video Generation Failed</h3>
              <p className="text-sm text-red-700">
                We encountered an error while generating the video. The case summary report is still available below.
              </p>
            </div>
          </div>
        )}
      </div>

      {/* PDF Section */}
      <div className="card-judicial">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-3">
            <FileText className="w-6 h-6 text-judicial-800" />
            <h2 className="text-2xl font-bold text-judicial-900">Case Summary Report</h2>
          </div>
          
          {resultsState.pdfStatus === 'ready' && resultsState.pdfUrl && (
            <button
              onClick={() => handleDownload(resultsState.pdfUrl!, `legalmind-report-${sessionId}.pdf`)}
              className="btn-judicial-outline flex items-center space-x-2"
            >
              <Download className="w-5 h-5" />
              <span>Download PDF</span>
            </button>
          )}
        </div>

        {resultsState.pdfStatus === 'generating' && (
          <div className="bg-judicial-50 rounded-lg p-8 text-center">
            <Loader2 className="w-12 h-12 mx-auto text-judicial-600 animate-spin mb-4" />
            <h3 className="text-lg font-semibold text-judicial-900 mb-2">
              Generating Case Report...
            </h3>
            <p className="text-judicial-700 mb-4">
              Compiling comprehensive case summary with transcripts and legal analysis
            </p>
            <div className="max-w-md mx-auto">
              <div className="bg-judicial-200 rounded-full h-2 overflow-hidden">
                <div
                  className="bg-judicial-600 h-full transition-all duration-500"
                  style={{ width: `${resultsState.pdfProgress}%` }}
                />
              </div>
              <p className="text-sm text-judicial-600 mt-2">
                {resultsState.pdfProgress}% complete
              </p>
            </div>
          </div>
        )}

        {resultsState.pdfStatus === 'ready' && resultsState.pdfUrl && (
          <div className="bg-judicial-50 rounded-lg overflow-hidden" style={{ height: '800px' }}>
            <iframe
              src={`${resultsState.pdfUrl}#toolbar=1`}
              className="w-full h-full border-0"
              title="Case Summary Report"
            />
          </div>
        )}

        {resultsState.pdfStatus === 'error' && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-6 flex items-start space-x-3">
            <AlertCircle className="w-6 h-6 text-red-600 flex-shrink-0" />
            <div>
              <h3 className="font-semibold text-red-900 mb-1">Report Generation Failed</h3>
              <p className="text-sm text-red-700">
                We encountered an error while generating the PDF report. Please try again or contact support.
              </p>
            </div>
          </div>
        )}
      </div>

      {/* Info Section */}
      <div className="mt-8 bg-judicial-100 rounded-lg p-6">
        <h3 className="font-bold text-judicial-900 mb-3">About Your Deliverables</h3>
        <div className="grid md:grid-cols-2 gap-4 text-sm text-judicial-700">
          <div>
            <h4 className="font-semibold mb-2">📹 Courtroom Video</h4>
            <ul className="list-disc list-inside space-y-1">
              <li>Cinematic 3D animated courtroom environment</li>
              <li>Character emotions and facial expressions</li>
              <li>Lip-synced dialogue for all agents</li>
              <li>Dramatic camera angles and transitions</li>
              <li>Background ambient sounds and music</li>
            </ul>
          </div>
          <div>
            <h4 className="font-semibold mb-2">📄 Case Report</h4>
            <ul className="list-disc list-inside space-y-1">
              <li>Complete case background and summary</li>
              <li>Full courtroom debate transcript</li>
              <li>Evidence chain analysis</li>
              <li>Legal citations and references</li>
              <li>Judge's verdict with detailed reasoning</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
