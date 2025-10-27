import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'LegalMind - AI-Powered Judicial Courtroom Simulator',
  description: 'Where Artificial Intelligence meets Justice. An immersive, multi-agent AI courtroom experience.',
  keywords: ['legal', 'AI', 'courtroom', 'simulator', 'justice', 'law'],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="courtroom-bg min-h-screen">
        <header className="bg-gradient-to-r from-judicial-900 via-judicial-800 to-judicial-900 text-white shadow-2xl border-b-4 border-courtroom-gold">
          <div className="container mx-auto px-4 py-6">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <div className="text-5xl animate-pulse">⚖️</div>
                <div>
                  <h1 className="text-3xl font-bold font-legal tracking-wide">LegalMind</h1>
                  <p className="text-sm text-judicial-200 font-medium">AI-Powered Judicial Courtroom Simulator</p>
                </div>
              </div>
              <div className="text-right hidden md:block">
                <p className="text-sm text-courtroom-gold italic font-semibold">
                  "Where Artificial Intelligence meets Justice"
                </p>
                <p className="text-xs text-judicial-300 mt-1">
                  Powered by Gemini 2.5 & Veo 3
                </p>
              </div>
            </div>
          </div>
        </header>
        
        <main className="container mx-auto px-4 py-8">
          {children}
        </main>
        
        <footer className="bg-gradient-to-r from-judicial-900 via-judicial-800 to-judicial-900 text-white mt-16 border-t-4 border-courtroom-gold">
          <div className="container mx-auto px-4 py-8">
            <div className="grid md:grid-cols-3 gap-6 text-center md:text-left">
              <div>
                <h3 className="font-bold text-lg mb-2 text-courtroom-gold">LegalMind</h3>
                <p className="text-sm text-judicial-300">
                  Educational and analytical tool for legal simulation
                </p>
              </div>
              <div>
                <h3 className="font-bold text-lg mb-2 text-courtroom-gold">Technology</h3>
                <p className="text-sm text-judicial-300">
                  Gemini 2.5 Flash • Veo 3 • Imagen 4
                </p>
                <p className="text-xs text-judicial-400 mt-1">
                  Google Cloud Run Infrastructure
                </p>
              </div>
              <div>
                <h3 className="font-bold text-lg mb-2 text-courtroom-gold">Legal Notice</h3>
                <p className="text-xs text-judicial-300">
                  For educational purposes only. Not legal advice.
                </p>
              </div>
            </div>
            <div className="text-center mt-6 pt-6 border-t border-judicial-700">
              <p className="text-sm text-judicial-400">
                © 2025 LegalMind. All rights reserved.
              </p>
            </div>
          </div>
        </footer>
      </body>
    </html>
  );
}
