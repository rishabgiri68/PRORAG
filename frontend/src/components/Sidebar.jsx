import React from 'react';
import { BookOpen, Library, Layers, Sliders, FileText, CheckCircle2, Cpu } from 'lucide-react';

export default function Sidebar({
  activeView,
  setActiveView,
  stats,
  health,
  onOpenSettings
}) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-icon">
          <BookOpen size={18} />
        </div>
        <span className="brand-title">ProRAG</span>
        <span className="brand-badge">PRO v2.0</span>
      </div>

      <nav className="nav-group">
        <button
          className={`nav-item ${activeView === 'chat' ? 'active' : ''}`}
          onClick={() => setActiveView('chat')}
        >
          <BookOpen size={17} />
          <span>Research Assistant</span>
        </button>

        <button
          className={`nav-item ${activeView === 'documents' ? 'active' : ''}`}
          onClick={() => setActiveView('documents')}
        >
          <Library size={17} />
          <span>Document Library</span>
          {stats.total_documents > 0 && (
            <span style={{ marginLeft: 'auto', fontSize: '0.75rem', opacity: 0.7 }}>
              {stats.total_documents}
            </span>
          )}
        </button>

        <button
          className={`nav-item ${activeView === 'chunks' ? 'active' : ''}`}
          onClick={() => setActiveView('chunks')}
        >
          <Layers size={17} />
          <span>Chunk Inspector</span>
        </button>

        <button
          className="nav-item"
          onClick={onOpenSettings}
        >
          <Sliders size={17} />
          <span>RAG Configuration</span>
        </button>
      </nav>

      <div className="sidebar-stats">
        <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 4 }}>
          <CheckCircle2 size={13} color="var(--accent-color)" />
          <span style={{ fontWeight: 600, fontSize: '0.78rem' }}>RAG Engine Online</span>
        </div>
        
        <div className="stats-row">
          <span>Active Provider:</span>
          <span className="stats-val" style={{ textTransform: 'capitalize' }}>
            {health.active_provider || 'Local'}
          </span>
        </div>

        <div className="stats-row">
          <span>Indexed Documents:</span>
          <span className="stats-val">{stats.total_documents || 0}</span>
        </div>

        <div className="stats-row">
          <span>Total Chunks:</span>
          <span className="stats-val">{stats.total_chunks || 0}</span>
        </div>

        <div className="stats-row">
          <span>Vector Index:</span>
          <span className="stats-val">Hybrid Cosine</span>
        </div>
      </div>
    </aside>
  );
}
