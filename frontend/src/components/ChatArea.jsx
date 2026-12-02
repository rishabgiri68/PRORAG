import React, { useState, useRef, useEffect } from 'react';
import { Send, Sparkles, Layers, SlidersHorizontal, X, ArrowUpRight, Loader2, BookOpen } from 'lucide-react';
import MessageItem from './MessageItem';
import SourceCard from './SourceCard';

const SUGGESTIONS = [
  {
    title: "Parametric vs Non-Parametric Memory",
    query: "Explain the difference between parametric memory and non-parametric memory in RAG systems.",
  },
  {
    title: "Dense Embeddings & Vector Search",
    query: "How do dense vector embeddings and nearest neighbor indexes like FAISS work?",
  },
  {
    title: "Hybrid Search & Reciprocal Rank Fusion",
    query: "Why is hybrid search with dense and sparse BM25 retrieval superior to dense vectors alone?",
  },
  {
    title: "Document Chunking Strategies",
    query: "What are the recommended strategies for chunking documents and chunk overlap in RAG?",
  }
];

export default function ChatArea({
  messages,
  loading,
  onSendMessage,
  activeSources,
  selectedSourceRank,
  setSelectedSourceRank,
  settings,
  onUpdateSettings
}) {
  const [input, setInput] = useState('');
  const [drawerOpen, setDrawerOpen] = useState(false);
  const scrollRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, loading]);

  useEffect(() => {
    if (activeSources && activeSources.length > 0) {
      setDrawerOpen(true);
    }
  }, [activeSources]);

  const handleSubmit = (e) => {
    if (e) e.preventDefault();
    if (!input.trim() || loading) return;
    onSendMessage(input.trim());
    setInput('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handleSelectCitation = (rank) => {
    setSelectedSourceRank(rank);
    setDrawerOpen(true);
  };

  return (
    <div className="chat-layout">
      {/* Center Chat View */}
      <div className="chat-center">
        <div className="messages-scroll" ref={scrollRef}>
          {messages.length === 0 ? (
            <div className="welcome-hero">
              <div style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: 6,
                padding: '4px 12px',
                borderRadius: '999px',
                background: 'var(--panel-alt)',
                fontSize: '0.8rem',
                fontWeight: 600,
                color: 'var(--ink-secondary)',
                marginBottom: 16
              }}>
                <Sparkles size={14} color="var(--accent-color)" />
                State-of-the-Art Research Assistant
              </div>

              <h1>Ask your research library</h1>
              <p>
                Inquire about anything within your indexed documents. ProRAG retrieves verified context passages and attributes every sentence with verifiable citations.
              </p>

              <div className="prompt-suggestions">
                {SUGGESTIONS.map((item, i) => (
                  <div
                    key={i}
                    className="suggestion-card"
                    onClick={() => {
                      setInput(item.query);
                      onSendMessage(item.query);
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                      <h4>{item.title}</h4>
                      <ArrowUpRight size={14} color="var(--ink-muted)" />
                    </div>
                    <p>{item.query}</p>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            messages.map((msg, i) => (
              <MessageItem
                key={i}
                message={msg}
                onSelectSource={handleSelectCitation}
              />
            ))
          )}

          {loading && (
            <div className="message-bubble assistant-bubble" style={{ maxWidth: '300px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10, color: 'var(--ink-secondary)', fontSize: '0.9rem' }}>
                <Loader2 size={18} className="animate-spin" style={{ animation: 'spin 1s linear infinite' }} />
                <span>Retrieving context & synthesizing...</span>
              </div>
            </div>
          )}
        </div>

        {/* Floating Input Bar */}
        <div className="input-floating-bar">
          <div className="input-row">
            <textarea
              className="chat-input"
              placeholder="Ask a question about your indexed documents..."
              rows={1}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
            />

            <button
              className="send-btn"
              disabled={!input.trim() || loading}
              onClick={handleSubmit}
              title="Submit query"
            >
              <Send size={16} />
            </button>
          </div>

          <div className="input-footer">
            <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: 6, cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={settings.hybrid_search}
                  onChange={(e) => onUpdateSettings({ hybrid_search: e.target.checked })}
                  style={{ accentColor: 'var(--accent-color)' }}
                />
                <span>Hybrid Search</span>
              </label>

              <span>•</span>

              <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
                <span>Top-K:</span>
                <select
                  value={settings.top_k}
                  onChange={(e) => onUpdateSettings({ top_k: parseInt(e.target.value, 10) })}
                  style={{
                    background: 'transparent',
                    border: '1px solid var(--border-color)',
                    borderRadius: '4px',
                    color: 'var(--ink-primary)',
                    fontSize: '0.75rem',
                    padding: '1px 4px'
                  }}
                >
                  <option value={2}>2</option>
                  <option value={3}>3</option>
                  <option value={5}>5</option>
                  <option value={8}>8</option>
                </select>
              </div>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
              {activeSources && activeSources.length > 0 && (
                <button
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: 4,
                    color: 'var(--accent-color)',
                    fontWeight: 600,
                    fontSize: '0.75rem'
                  }}
                  onClick={() => setDrawerOpen(!drawerOpen)}
                >
                  <Layers size={13} />
                  <span>{drawerOpen ? 'Hide Evidence' : `View ${activeSources.length} Sources`}</span>
                </button>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Side Drawer for Evidence & Sources */}
      {drawerOpen && activeSources && activeSources.length > 0 && (
        <aside className="source-drawer">
          <div className="drawer-header">
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <Layers size={16} color="var(--accent-color)" />
              <h3 style={{ fontSize: '0.92rem', fontWeight: 600 }}>Retrieved Evidence ({activeSources.length})</h3>
            </div>
            <button className="icon-btn" style={{ width: 28, height: 28 }} onClick={() => setDrawerOpen(false)}>
              <X size={16} />
            </button>
          </div>

          <div className="drawer-content">
            {activeSources.map((source) => (
              <SourceCard
                key={source.rank}
                source={source}
                isSelected={selectedSourceRank === source.rank}
                onClick={() => setSelectedSourceRank(source.rank)}
              />
            ))}
          </div>
        </aside>
      )}
    </div>
  );
}
