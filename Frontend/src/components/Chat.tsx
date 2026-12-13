import { useState } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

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

interface ChatMessage {
  type: 'user' | 'assistant';
  content: string;
  timestamp: number;
  relevant_files?: string[];
  relevance_scores?: number[];
}

interface ChatProps {
  repoUrl: string;
  repoData: AnalysisData | null;
  messages: ChatMessage[];        
  setMessages: (msgs: ChatMessage[] | ((prev: ChatMessage[]) => ChatMessage[])) => void;  
}

export default function Chat({ repoUrl, repoData, messages, setMessages }: ChatProps) {
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!input.trim() || !repoUrl) return;

    // Add user message to chat
    const userMessage: ChatMessage = {
      type: 'user',
      content: input,
      timestamp: Date.now(),
    };
    
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      // Send to backend
      const response = await axios.post('http://localhost:8000/ask', {
        repo_url: repoUrl,
        question: input,
      });

      // Add assistant response
      const assistantMessage: ChatMessage = {
        type: 'assistant',
        content: response.data.answer,
        timestamp: Date.now(),
        relevant_files: response.data.relevant_files || [],
        relevance_scores: response.data.relevance_scores || [],
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      const errorMessage: ChatMessage = {
        type: 'assistant',
        content: 'Sorry, there was an error processing your request. Please try again later.',
        timestamp: Date.now(),
      };
      setMessages(prev => [...prev, errorMessage]);
      console.error('Chat error:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-container">
      <div className="chat-header">
        <h2>Code Q&A 💬</h2>
        <p className="chat-subtitle">Ask questions about your repository.</p>
        
        {repoData && (
          <div className="repo-info-badge">
            <span className="badge-label">Repository:</span>
            <span className="badge-value">{repoUrl.replace('https://github.com/', '')}</span>
            <span className="badge-label">Indexed Files:</span>
            <span className="badge-value">{repoData.total_files}</span>
          </div>
        )}
      </div>

      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="empty-chat">
            <div className="empty-icon">💬</div>
            <h3>Ask a Question</h3>
            <p>Ask questions about the repository's code.</p>  
            <div className="example-questions">
              <p className="example-label">Try It Out:</p>
              <ul>
                <li>What does this repo do?</li>
                <li>What is the main architecture?</li>
                <li>What are the key functions?</li>
                <li>How is error handling implemented?</li>
              </ul>
            </div>
          </div>
        )}

        {messages.map((msg, idx) => (
          <div key={idx} className={`message message-${msg.type}`}>
            <div className="message-content">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {msg.content}
              </ReactMarkdown>
            </div>
            
            {msg.type === 'assistant' && msg.relevant_files && msg.relevant_files.length > 0 && (
              <div className="relevant-files">
                <span className="files-label">📄 Files:</span>
                <div className="files-list">
                  {msg.relevant_files.map((file, i) => (
                    <span key={i} className="file-badge">
                      {file}
                      {msg.relevance_scores && msg.relevance_scores[i] && (
                        <span className="relevance-score">
                          {(msg.relevance_scores[i] * 100).toFixed(0)}%
                        </span>
                      )}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))}

        {loading && (
          <div className="message message-assistant">
            <div className="message-content loading">
              <span className="loading-dot"></span>
              <span className="loading-dot"></span>
              <span className="loading-dot"></span>
            </div>
          </div>
        )}
      </div>

      <form className="chat-input-form" onSubmit={handleSendMessage}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask your question: "
          disabled={loading}
          className="chat-input"
        />
        <button 
          type="submit" 
          disabled={loading || !input.trim()}
          className="send-button"
        >
          {loading ? '...' : '→'}
        </button>
      </form>
    </div>
  );
}