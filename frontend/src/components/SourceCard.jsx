import React from 'react';
import { FileText, Award, Layers } from 'lucide-react';

export default function SourceCard({ source, isSelected, onClick }) {
  return (
    <div
      onClick={onClick}
      style={{
        padding: '14px',
        borderRadius: 'var(--radius-md)',
        background: isSelected ? 'var(--panel-alt)' : 'var(--panel-bg)',
        border: `1px solid ${isSelected ? 'var(--accent-color)' : 'var(--border-color)'}`,
        boxShadow: isSelected ? 'var(--shadow-md)' : 'var(--shadow-sm)',
        cursor: 'pointer',
        transition: 'all 0.15s ease',
        display: 'flex',
        flexDirection: 'column',
        gap: '8px'
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
          <span className="citation-chip">[{source.rank}]</span>
          <span style={{ fontSize: '0.85rem', fontWeight: 600, maxWidth: '170px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={source.source}>
            {source.source}
          </span>
        </div>

        <span style={{
          fontSize: '0.72rem',
          fontWeight: 700,
          color: 'var(--accent-color)',
          background: 'var(--accent-soft)',
          padding: '2px 6px',
          borderRadius: '4px'
        }}>
          {source.similarity_pct || `${Math.round(source.score * 100)}%`} Match
        </span>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '10px', fontSize: '0.72rem', color: 'var(--ink-muted)' }}>
        <span>Page {source.page || 1}</span>
        <span>•</span>
        <span>Chunk #{source.chunk_index || source.rank}</span>
      </div>

      <p style={{
        fontSize: '0.82rem',
        color: 'var(--ink-secondary)',
        lineHeight: 1.5,
        display: '-webkit-box',
        WebkitLineClamp: isSelected ? 12 : 4,
        WebkitBoxOrient: 'vertical',
        overflow: 'hidden',
        fontFamily: 'var(--font-serif)',
        borderLeft: '2px solid var(--border-color)',
        paddingLeft: '8px',
        margin: 0
      }}>
        "{source.content}"
      </p>
    </div>
  );
}
