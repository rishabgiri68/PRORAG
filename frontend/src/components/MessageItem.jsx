import React, { useState } from 'react';
import { Copy, Check, Sparkles, Clock, CheckCircle2, FileText, ChevronRight } from 'lucide-react';

export default function MessageItem({ message, onSelectSource }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(message.answer || message.text || '');
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  if (message.role === 'user') {
    return (
      <div className="message-bubble user-bubble">
        {message.text}
      </div>
    );
  }

  // Parse text and replace [1], [2], etc. with interactive chips
  const renderFormattedAnswer = (text) => {
    if (!text) return null;
    const parts = text.split(/(\[\d+\])/g);

    return parts.map((part, index) => {
      const match = part.match(/\[(\d+)\]/);
      if (match) {
        const num = parseInt(match[1], 10);
        return (
          <span
            key={index}
            className="citation-chip"
            onClick={() => onSelectSource && onSelectSource(num)}
            title={`View evidence chunk [${num}]`}
          >
            [{num}]
          </span>
        );
      }
      return <span key={index}>{part}</span>;
    });
  };

  return (
    <div className="message-bubble assistant-bubble">
      <div className="assistant-meta">
        <Sparkles size={14} color="var(--accent-color)" />
        <span style={{ fontWeight: 600 }}>ProRAG Knowledge Synthesis</span>

        {message.confidence !== undefined && (
          <span style={{ marginLeft: 'auto', display: 'flex', alignItems: 'center', gap: 4 }}>
            <CheckCircle2 size={12} color="var(--accent-color)" />
            {Math.round(message.confidence * 100)}% Grounded Confidence
          </span>
        )}

        {message.latency && (
          <span style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
            <Clock size={12} />
            {message.latency}
          </span>
        )}

        <button
          className="icon-btn"
          style={{ width: 28, height: 28, marginLeft: 4 }}
          onClick={handleCopy}
          title="Copy Response"
        >
          {copied ? <Check size={14} color="var(--accent-color)" /> : <Copy size={14} />}
        </button>
      </div>

      <div className="assistant-body">
        {renderFormattedAnswer(message.answer)}
      </div>

      {message.findings && message.findings.length > 0 && (
        <div className="findings-container">
          <div className="findings-title">Key Synthesized Findings</div>
          <ul className="findings-list">
            {message.findings.map((f, i) => (
              <li key={i}>{renderFormattedAnswer(f)}</li>
            ))}
          </ul>
        </div>
      )}

      {message.sources && message.sources.length > 0 && (
        <div className="sources-bar">
          <span style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--ink-muted)', alignSelf: 'center' }}>
            Retrieved Sources:
          </span>
          {message.sources.map((src, i) => (
            <button
              key={i}
              className="source-pill"
              onClick={() => onSelectSource && onSelectSource(src.rank)}
              title={`Examine ${src.source} (Page ${src.page})`}
            >
              <FileText size={12} />
              <span>[{src.rank}] {src.source}</span>
              <span style={{ fontWeight: 700, color: 'var(--accent-color)' }}>
                {src.similarity_pct || `${Math.round(src.score * 100)}%`}
              </span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
