import { useState } from 'react';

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

interface DashboardProps {
  // repoUrl: string;
  analysisData: AnalysisData | null;
  onAnalyze: (url: string) => Promise<void>;
  loading: boolean;
  error: string;
}

export default function Dashboard({ 
  // repoUrl, 
  analysisData, 
  onAnalyze, 
  loading, 
  error 
}: DashboardProps) {
  const [inputUrl, setInputUrl] = useState('');

  if (!analysisData) {
    return (
      <div className="dashboard">
        <div className="input-section">
          <h2>🔍 GitHub Repository Analyzer</h2>
          <p>Enter a GitHub repository URL to analyze</p>
          <div className="input-group">
            <input 
              type="text" 
              value={inputUrl}
              onChange={(e) => setInputUrl(e.target.value)}
              placeholder="e.g., https://github.com/facebook/react"
              onKeyPress={(e) => {
                if (e.key === 'Enter' && inputUrl.trim()) {
                  onAnalyze(inputUrl);
                }
              }}
              disabled={loading}
              className="url-input"
            />
            <button 
              onClick={() => {
                if (inputUrl.trim()) {
                  onAnalyze(inputUrl);
                }
              }} 
              disabled={loading}
              className="analyze-button"
            >
              {loading ? '⏳ Analyzing...' : '🚀 Analyze'}
            </button>
          </div>
          {error && <div className="error-message">❌ {error}</div>}
        </div>
      </div>
    );
  }

  if (analysisData.error) {
    return (
      <div className="dashboard error-message">
        ❌ Error: {analysisData.error}
      </div>
    );
  }

  return (
    <div className="dashboard">
      <div className="repo-header">
        <h1>📊 {analysisData.repo_name}</h1>
      </div>

      <div className="github-stats">
        <div className="stat-item">
          <span className="stat-label">⭐ Stars</span>
          <span className="stat-number">{analysisData.stars}</span>
        </div>
        <div className="stat-item">
          <span className="stat-label">🔀 Forks</span>
          <span className="stat-number">{analysisData.forks}</span>
        </div>
        <div className="stat-item">
          <span className="stat-label">📅 Created</span>
          <span className="stat-number">{analysisData.created_at}</span>
        </div>
        <div className="stat-item">
          <span className="stat-label">📝 Updated</span>
          <span className="stat-number">{analysisData.updated_at}</span>
        </div>
      </div>

      <div className="dashboard-grid">
        <div className="stat-card">
          <h3>🐍 Python Files</h3>
          <p className="stat-value">{analysisData.python_files}</p>
        </div>
        <div className="stat-card">
          <h3>📓 Notebooks</h3>
          <p className="stat-value">{analysisData.notebooks}</p>
        </div>
        <div className="stat-card">
          <h3>📁 Total Files</h3>
          <p className="stat-value">{analysisData.total_files}</p>
        </div>
        <div className="stat-card">
          <h3>🎯 Best Accuracy</h3>
          <p className="stat-value">{analysisData.best_accuracy != null ? `${analysisData.best_accuracy}%` : 'N/A'}</p>
        </div>
        <div className="stat-card">
          <h3>📝 Total Lines</h3>
          <p className="stat-value">{analysisData.total_lines}</p>
        </div>
        <div className="stat-card">
          <h3>💾 Repo Size</h3>
          <p className="stat-value">{analysisData.repo_size_mb} MB</p>
        </div>
      </div>

      <div className="section">
        <h2>📊 Language Breakdown</h2>
        <div className="language-breakdown">
          {Object.entries(analysisData.language_breakdown).map(([lang, percentage]) => (
            <div key={lang} className="language-item">
              <div className="language-header">
                <span className="language-name">{lang}</span>
                <span className="language-percent">{percentage}%</span>
              </div>
              <div className="progress-bar">
                <div className="progress-fill" style={{ width: `${percentage}%` }}></div>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="section">
        <h2>📚 Libraries Used</h2>
        {analysisData.libraries.length > 0 ? (
          <div className="tags-container">
            {analysisData.libraries.map((lib) => (
              <span key={lib} className="tag">{lib}</span>
            ))}
          </div>
        ) : (
          <p>No libraries detected</p>
        )}
      </div>

      <div className="section">
        <h2>📂 Datasets Found</h2>
        {analysisData.datasets.length > 0 ? (
          <ul className="list">
            {analysisData.datasets.map((dataset) => (
              <li key={dataset}>📄 {dataset}</li>
            ))}
          </ul>
        ) : (
          <p>No datasets found</p>
        )}
      </div>

      <div className="section">
        <h2>🤖 Models Found</h2>
        {analysisData.models.length > 0 ? (
          <ul className="list">
            {analysisData.models.map((model) => (
              <li key={model}>🧠 {model}</li>
            ))}
          </ul>
        ) : (
          <p>No models found</p>
        )}
      </div>
    </div>
  );
}