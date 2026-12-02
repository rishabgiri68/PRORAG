import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import Sidebar from './components/Sidebar';
import ChatArea from './components/ChatArea';
import DocumentManager from './components/DocumentManager';
import ChunkInspectorModal from './components/ChunkInspectorModal';
import SettingsModal from './components/SettingsModal';

export default function App() {
  const [activeView, setActiveView] = useState('chat');
  const [theme, setTheme] = useState(() => localStorage.getItem('prorag_theme') || 'light');
  
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [activeSources, setActiveSources] = useState([]);
  const [selectedSourceRank, setSelectedSourceRank] = useState(null);

  const [documents, setDocuments] = useState([]);
  const [stats, setStats] = useState({ total_documents: 0, total_chunks: 0 });
  const [health, setHealth] = useState({});
  const [settings, setSettings] = useState({
    chunk_size: 800,
    chunk_overlap: 150,
    top_k: 3,
    hybrid_search: true,
    llm_provider: 'auto',
    model_name: 'auto',
    api_key: '',
    custom_base_url: 'http://localhost:20128/v1',
  });

  const [settingsOpen, setSettingsOpen] = useState(false);
  const [inspectingDoc, setInspectingDoc] = useState(null);

  // Sync theme
  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('prorag_theme', theme);
  }, [theme]);

  // Initial load
  useEffect(() => {
    loadHealth();
    loadSettings();
    loadDocuments();
  }, []);

  const loadHealth = async () => {
    try {
      const res = await fetch('/api/health');
      if (res.ok) {
        const data = await res.json();
        setHealth(data);
        setStats({
          total_documents: data.total_documents,
          total_chunks: data.total_chunks
        });
      }
    } catch (err) {
      console.error('Health check failed:', err);
    }
  };

  const loadSettings = async () => {
    try {
      const res = await fetch('/api/settings');
      if (res.ok) {
        const data = await res.json();
        setSettings(data);
      }
    } catch (err) {
      console.error('Settings load failed:', err);
    }
  };

  const loadDocuments = async () => {
    try {
      const res = await fetch('/api/documents');
      if (res.ok) {
        const data = await res.json();
        setDocuments(data.documents || []);
        setStats({
          total_documents: data.count,
          total_chunks: data.total_chunks
        });
      }
    } catch (err) {
      console.error('Documents load failed:', err);
    }
  };

  const handleSendMessage = async (queryText) => {
    if (!queryText.trim()) return;

    // Add user message
    const userMsg = { role: 'user', text: queryText };
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      const res = await fetch('/api/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          query: queryText,
          k: settings.top_k,
          hybrid: settings.hybrid_search
        })
      });

      if (!res.ok) {
        throw new Error(`HTTP error ${res.status}`);
      }

      const data = await res.json();
      const assistantMsg = {
        role: 'assistant',
        answer: data.answer,
        findings: data.findings || [],
        sources: data.sources || [],
        cited_sources: data.cited_sources || [],
        confidence: data.confidence,
        latency: data.latency,
        model_used: data.model_used
      };

      setMessages((prev) => [...prev, assistantMsg]);
      setActiveSources(data.sources || []);
      if (data.sources && data.sources.length > 0) {
        setSelectedSourceRank(data.sources[0].rank);
      }
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          answer: `Request error: Could not connect to RAG backend. (${err.message})`,
          sources: []
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async (file) => {
    const formData = new FormData();
    formData.append('file', file);

    const res = await fetch('/api/upload', {
      method: 'POST',
      body: formData,
    });

    if (!res.ok) {
      const err = await res.json();
      return { error: err.detail || 'Upload failed' };
    }

    const data = await res.json();
    loadDocuments();
    loadHealth();
    return data;
  };

  const handleDeleteDoc = async (filename) => {
    if (!window.confirm(`Are you sure you want to remove '${filename}' from the library?`)) return;

    try {
      const res = await fetch(`/api/documents/${encodeURIComponent(filename)}`, {
        method: 'DELETE'
      });
      if (res.ok) {
        loadDocuments();
        loadHealth();
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleSaveSettings = async (newSettings) => {
    try {
      const res = await fetch('/api/settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newSettings)
      });
      if (res.ok) {
        const data = await res.json();
        setSettings(data.settings);
        loadHealth();
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleExportChat = () => {
    if (messages.length === 0) return;
    let md = `# ProRAG Research Transcript\n\n*Exported on ${new Date().toLocaleString()}*\n\n---\n\n`;
    messages.forEach((m) => {
      if (m.role === 'user') {
        md += `### 👤 User Query\n\n${m.text}\n\n`;
      } else {
        md += `### 🤖 ProRAG Assistant\n\n${m.answer}\n\n`;
        if (m.sources && m.sources.length > 0) {
          md += `#### Citations & Sources\n`;
          m.sources.forEach((s) => {
            md += `- **[${s.rank}] ${s.source}** (Page ${s.page}, Match: ${s.similarity_pct}):\n  > "${s.content.replace(/\n/g, ' ')}"\n`;
          });
          md += `\n`;
        }
      }
      md += `---\n\n`;
    });

    const blob = new Blob([md], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `prorag-chat-${Date.now()}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleClearChat = () => {
    if (messages.length > 0 && window.confirm('Clear conversation history?')) {
      setMessages([]);
      setActiveSources([]);
      setSelectedSourceRank(null);
    }
  };

  return (
    <div className="app-container">
      <Sidebar
        activeView={activeView}
        setActiveView={setActiveView}
        stats={stats}
        health={health}
        onOpenSettings={() => setSettingsOpen(true)}
      />

      <div className="main-wrapper">
        <Header
          theme={theme}
          setTheme={setTheme}
          onOpenSettings={() => setSettingsOpen(true)}
          onClearChat={handleClearChat}
          onExportChat={handleExportChat}
          stats={stats}
          activeView={activeView}
          setActiveView={setActiveView}
        />

        {activeView === 'chat' && (
          <ChatArea
            messages={messages}
            loading={loading}
            onSendMessage={handleSendMessage}
            activeSources={activeSources}
            selectedSourceRank={selectedSourceRank}
            setSelectedSourceRank={setSelectedSourceRank}
            settings={settings}
            onUpdateSettings={handleSaveSettings}
          />
        )}

        {activeView === 'documents' && (
          <DocumentManager
            documents={documents}
            loading={loading}
            onUpload={handleUpload}
            onDelete={handleDeleteDoc}
            onInspectChunks={(docName) => {
              setInspectingDoc(docName);
              setActiveView('chunks');
            }}
            onRefresh={loadDocuments}
          />
        )}

        {activeView === 'chunks' && (
          <ChunkInspectorModal
            selectedDoc={inspectingDoc}
            documents={documents}
            onClose={() => setActiveView('documents')}
          />
        )}

        {settingsOpen && (
          <SettingsModal
            settings={settings}
            onSave={handleSaveSettings}
            onClose={() => setSettingsOpen(false)}
          />
        )}
      </div>
    </div>
  );
}
