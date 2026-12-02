import React from 'react';
import { Sun, Moon, Settings, Download, Trash2, Library, Sparkles, Database } from 'lucide-react';

export default function Header({
  theme,
  setTheme,
  onOpenSettings,
  onClearChat,
  onExportChat,
  stats,
  activeView,
  setActiveView
}) {
  return (
    <header className="top-header">
      <div className="header-title-box">
        <h2 className="header-title">
          {activeView === 'chat' && 'Research Knowledge Assistant'}
          {activeView === 'documents' && 'Document Library & Ingestion'}
          {activeView === 'chunks' && 'Chunk & Vector Inspector'}
        </h2>
        <span className="brand-badge">
          <Database size={11} style={{ marginRight: 4, display: 'inline' }} />
          {stats.total_chunks || 0} Chunks Indexed
        </span>
      </div>

      <div className="header-actions">
        {activeView === 'chat' && (
          <>
            <button
              className="icon-btn"
              onClick={onExportChat}
              title="Export Conversation to Markdown"
            >
              <Download size={17} />
            </button>
            <button
              className="icon-btn"
              onClick={onClearChat}
              title="Clear Conversation"
            >
              <Trash2 size={17} />
            </button>
          </>
        )}

        <button
          className="icon-btn"
          onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
          title={theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
        >
          {theme === 'dark' ? <Sun size={17} /> : <Moon size={17} />}
        </button>

        <button
          className="icon-btn"
          onClick={onOpenSettings}
          title="RAG & Model Settings"
        >
          <Settings size={17} />
        </button>
      </div>
    </header>
  );
}
