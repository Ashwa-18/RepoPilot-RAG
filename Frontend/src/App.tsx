import { useState } from 'react';
import axios from 'axios';
import Navbar from './components/Navbar';
import Dashboard from './components/Dashboard';
import Chat from './components/Chat';
import './App.css';

interface ChatMessage {
  type: 'user' | 'assistant';
  content: string;
  timestamp: number;
  relevant_files?: string[];
  relevance_scores?: number[];
}

interface AnalysisData {
  repo_name: string;
  stars: number;
  forks: number;
  created_at: string;
  updated_at: string;
  repo_size_mb: number;
  python_files: number;
  notebooks: number;
  total_files: number;
  total_lines: number;
  best_accuracy: number;
  libraries: string[];
  language_breakdown: Record<string, number>;
  datasets: string[];
  models: string[];
  error?: string;
}

function App() {
  const [activeTab, setActiveTab] = useState<'dashboard' | 'chat'>('dashboard');
  const [repoUrl, setRepoUrl] = useState('');
  const [analysisData, setAnalysisData] = useState<AnalysisData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([]);
  
  

  const analyzeRepo = async (url: string) => {
    if (!url.trim()) {
      setError('URL likho properly');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const response = await axios.post('http://localhost:8000/analyze', {
        url: url,
      });

      if (response.data.success) {
        setRepoUrl(url);
        setAnalysisData(response.data.data);
        setActiveTab('dashboard');
      } else {
        setError(response.data.error || 'Analysis fail');
      }
    } catch (err) {
      setError('❌ Failed to analyze. URL check karo.');
      console.error('Analysis error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <Navbar activeTab={activeTab} setActiveTab={setActiveTab} />

      <main className="main-content">
        {activeTab === 'dashboard' ? (
          <Dashboard
            // repoUrl={repoUrl}
            analysisData={analysisData}
            onAnalyze={analyzeRepo}
            loading={loading}
            error={error}
          />
        ) : (
          <Chat 
          repoUrl={repoUrl} 
          repoData={analysisData} 
          messages={chatMessages}
          setMessages={setChatMessages} />
        )}
      </main>
    </div>
  );
}

export default App;