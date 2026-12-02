import React, { useState, useRef } from 'react';
import { Upload, FileText, Trash2, Eye, CheckCircle2, AlertCircle, Loader2, ArrowLeft, RefreshCw } from 'lucide-react';

export default function DocumentManager({
  documents,
  loading,
  onUpload,
  onDelete,
  onInspectChunks,
  onRefresh
}) {
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState(null);
  const fileInputRef = useRef(null);

  const handleFiles = async (files) => {
    if (!files || files.length === 0) return;
    setUploading(true);
    setMessage(null);

    try {
      for (let i = 0; i < files.length; i++) {
        const file = files[i];
        const res = await onUpload(file);
        if (res && res.error) {
          setMessage({ type: 'error', text: `${file.name}: ${res.error}` });
        } else {
          setMessage({ type: 'success', text: `Successfully indexed ${file.name}` });
        }
      }
    } catch (err) {
      setMessage({ type: 'error', text: `Upload error: ${err.message}` });
    } finally {
      setUploading(false);
      if (onRefresh) onRefresh();
    }
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFiles(e.dataTransfer.files);
    }
  };

  const formatBytes = (bytes) => {
    if (!bytes) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return `${parseFloat((bytes / Math.pow(k, i)).toFixed(1))} ${sizes[i]}`;
  };

  return (
    <div style={{ padding: '32px 40px', maxWidth: '1000px', margin: '0 auto', overflowY: 'auto', height: 'calc(100vh - 60px)' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '24px' }}>
        <div>
          <h2 style={{ fontSize: '1.4rem', fontWeight: 700, letterSpacing: '-0.02em', marginBottom: '4px' }}>
            Document Library
          </h2>
          <p style={{ color: 'var(--ink-secondary)', fontSize: '0.9rem' }}>
            Upload PDFs, Markdown guides, and datasets to index into your vector knowledge base.
          </p>
        </div>

        <button className="icon-btn" onClick={onRefresh} title="Refresh documents list">
          <RefreshCw size={17} />
        </button>
      </div>

      {/* Upload Dropzone */}
      <div
        className={`dropzone ${dragActive ? 'active' : ''}`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current && fileInputRef.current.click()}
        style={{ marginBottom: '28px' }}
      >
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept=".pdf,.txt,.md,.markdown,.json,.csv"
          style={{ display: 'none' }}
          onChange={(e) => handleFiles(e.target.files)}
        />

        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '10px' }}>
          <div style={{
            width: 48,
            height: 48,
            borderRadius: '50%',
            background: 'var(--panel-bg)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: 'var(--accent-color)',
            boxShadow: 'var(--shadow-sm)'
          }}>
            {uploading ? <Loader2 size={24} style={{ animation: 'spin 1s linear infinite' }} /> : <Upload size={22} />}
          </div>

          <div>
            <span style={{ fontWeight: 600, fontSize: '0.95rem' }}>
              {uploading ? 'Processing & Vectorizing Chunks...' : 'Click or drag files here to upload'}
            </span>
            <p style={{ fontSize: '0.8rem', color: 'var(--ink-muted)', marginTop: '4px' }}>
              Supports PDF, Markdown (.md), Plain Text (.txt), JSON, and CSV
            </p>
          </div>
        </div>
      </div>

      {message && (
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          padding: '12px 16px',
          borderRadius: 'var(--radius-sm)',
          background: message.type === 'error' ? 'var(--danger-soft)' : 'var(--accent-soft)',
          color: message.type === 'error' ? 'var(--danger-color)' : 'var(--accent-text)',
          fontSize: '0.88rem',
          marginBottom: '24px'
        }}>
          {message.type === 'error' ? <AlertCircle size={16} /> : <CheckCircle2 size={16} />}
          <span>{message.text}</span>
        </div>
      )}

      {/* Documents Table */}
      <div style={{
        background: 'var(--panel-bg)',
        border: '1px solid var(--border-color)',
        borderRadius: 'var(--radius-md)',
        overflow: 'hidden',
        boxShadow: 'var(--shadow-sm)'
      }}>
        <table className="doc-table">
          <thead>
            <tr>
              <th>Document</th>
              <th>Format</th>
              <th>Size</th>
              <th>Indexed Chunks</th>
              <th style={{ textAlign: 'right' }}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {documents.length === 0 ? (
              <tr>
                <td colSpan="5" style={{ textAlign: 'center', padding: '36px', color: 'var(--ink-muted)' }}>
                  No documents in your library yet. Upload a file above to begin.
                </td>
              </tr>
            ) : (
              documents.map((doc, idx) => (
                <tr key={idx}>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <FileText size={16} color="var(--accent-color)" />
                      <span style={{ fontWeight: 600 }}>{doc.name}</span>
                    </div>
                  </td>
                  <td>
                    <span style={{
                      fontSize: '0.72rem',
                      fontWeight: 700,
                      padding: '2px 6px',
                      borderRadius: '4px',
                      background: 'var(--panel-alt)',
                      color: 'var(--ink-secondary)'
                    }}>
                      {doc.type}
                    </span>
                  </td>
                  <td style={{ color: 'var(--ink-muted)' }}>
                    {formatBytes(doc.size)}
                  </td>
                  <td>
                    <span style={{
                      fontWeight: 600,
                      color: 'var(--accent-color)',
                      background: 'var(--accent-soft)',
                      padding: '2px 8px',
                      borderRadius: '999px',
                      fontSize: '0.78rem'
                    }}>
                      {doc.chunks} chunks
                    </span>
                  </td>
                  <td style={{ textAlign: 'right' }}>
                    <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '6px' }}>
                      <button
                        className="icon-btn"
                        style={{ width: 30, height: 30 }}
                        onClick={() => onInspectChunks(doc.name)}
                        title="Inspect Chunks"
                      >
                        <Eye size={15} />
                      </button>
                      <button
                        className="icon-btn"
                        style={{ width: 30, height: 30, color: 'var(--danger-color)' }}
                        onClick={() => onDelete(doc.name)}
                        title="Delete Document & Remove Chunks"
                      >
                        <Trash2 size={15} />
                      </button>
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
