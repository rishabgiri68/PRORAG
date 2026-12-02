import React, { useState, useEffect } from 'react';
import { Layers, X, FileText, Search } from 'lucide-react';

export default function ChunkInspectorModal({
  selectedDoc,
  documents,
  onClose
}) {
  const [currentFile, setCurrentFile] = useState(selectedDoc || (documents[0]?.name || ''));
  const [chunks, setChunks] = useState([]);
  const [loading, setLoading] = useState(false);
  const [searchFilter, setSearchFilter] = useState('');

  useEffect(() => {
    if (currentFile) {
      fetchChunks(currentFile);
    }
  }, [currentFile]);

  const fetchChunks = async (filename) => {
    setLoading(true);
    try {
      const res = await fetch(`/api/documents/${encodeURIComponent(filename)}/chunks`);
      const data = await res.json();
      setChunks(data.chunks || []);
    } catch (err) {
      console.error(err);
      setChunks([]);
    } finally {
      setLoading(false);
    }
  };

  const filteredChunks = chunks.filter(c =>
    c.page_content.toLowerCase().includes(searchFilter.toLowerCase())
  );

  return (
    <div style={{ padding: '32px 40px', maxWidth: '1000px', margin: '0 auto', overflowY: 'auto', height: 'calc(100vh - 60px)' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '24px' }}>
        <div>
          <h2 style={{ fontSize: '1.4rem', fontWeight: 700, letterSpacing: '-0.02em', marginBottom: '4px' }}>
            Vector & Chunk Inspector
          </h2>
          <p style={{ color: 'var(--ink-secondary)', fontSize: '0.9rem' }}>
            Inspect how documents are segmented into semantic vector chunks for retrieval.
          </p>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <select
            value={currentFile}
            onChange={(e) => setCurrentFile(e.target.value)}
            style={{
              padding: '8px 12px',
              borderRadius: 'var(--radius-sm)',
              border: '1px solid var(--border-color)',
              background: 'var(--panel-bg)',
              color: 'var(--ink-primary)',
              fontSize: '0.88rem'
            }}
          >
            {documents.map((d, i) => (
              <option key={i} value={d.name}>{d.name} ({d.chunks} chunks)</option>
            ))}
          </select>
        </div>
      </div>

      <div style={{
        display: 'flex',
        alignItems: 'center',
        gap: '10px',
        background: 'var(--panel-bg)',
        border: '1px solid var(--border-color)',
        borderRadius: 'var(--radius-md)',
        padding: '8px 14px',
        marginBottom: '20px'
      }}>
        <Search size={16} color="var(--ink-muted)" />
        <input
          type="text"
          placeholder="Filter chunks by keyword..."
          value={searchFilter}
          onChange={(e) => setSearchFilter(e.target.value)}
          style={{
            flex: 1,
            border: 'none',
            background: 'transparent',
            outline: 'none',
            fontSize: '0.9rem',
            color: 'var(--ink-primary)'
          }}
        />
        <span style={{ fontSize: '0.78rem', color: 'var(--ink-muted)' }}>
          {filteredChunks.length} of {chunks.length} chunks
        </span>
      </div>

      {loading ? (
        <div style={{ textAlign: 'center', padding: '40px', color: 'var(--ink-muted)' }}>
          Loading chunk vectors...
        </div>
      ) : filteredChunks.length === 0 ? (
        <div style={{ textAlign: 'center', padding: '40px', color: 'var(--ink-muted)' }}>
          No chunks match your search criteria.
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
          {filteredChunks.map((chunk, idx) => (
            <div
              key={idx}
              style={{
                background: 'var(--panel-bg)',
                border: '1px solid var(--border-color)',
                borderRadius: 'var(--radius-md)',
                padding: '16px 20px',
                boxShadow: 'var(--shadow-sm)'
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '10px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span className="citation-chip">#{chunk.metadata?.chunk_index || idx + 1}</span>
                  <span style={{ fontWeight: 600, fontSize: '0.85rem' }}>Page {chunk.metadata?.page || 1}</span>
                </div>
                <span style={{ fontSize: '0.75rem', color: 'var(--ink-muted)' }}>
                  {chunk.page_content.length} characters ({chunk.page_content.split(/\s+/).length} words)
                </span>
              </div>

              <div style={{
                fontFamily: 'var(--font-serif)',
                fontSize: '0.92rem',
                lineHeight: 1.6,
                color: 'var(--ink-secondary)',
                whiteSpace: 'pre-wrap',
                background: 'var(--panel-alt)',
                padding: '12px 14px',
                borderRadius: 'var(--radius-sm)'
              }}>
                {chunk.page_content}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
