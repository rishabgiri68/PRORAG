import React, { useState } from 'react';
import { X, Sliders, Key, Cpu, Database, Check } from 'lucide-react';

export default function SettingsModal({
  settings,
  onSave,
  onClose
}) {
  const [formData, setFormData] = useState({ ...settings });
  const [saved, setSaved] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();
    onSave(formData);
    setSaved(true);
    setTimeout(() => {
      setSaved(false);
      onClose();
    }, 1000);
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-card" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <Sliders size={18} color="var(--accent-color)" />
            <h3 style={{ fontSize: '1.05rem', fontWeight: 600 }}>RAG & Generation Configuration</h3>
          </div>
          <button className="icon-btn" onClick={onClose}>
            <X size={18} />
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            {/* LLM Provider */}
            <div>
              <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 600, marginBottom: 6 }}>
                LLM Provider
              </label>
              <select
                value={formData.llm_provider || 'auto'}
                onChange={(e) => setFormData({ ...formData, llm_provider: e.target.value })}
                style={{
                  width: '100%',
                  padding: '9px 12px',
                  borderRadius: 'var(--radius-sm)',
                  border: '1px solid var(--border-color)',
                  background: 'var(--panel-alt)',
                  color: 'var(--ink-primary)',
                  fontSize: '0.9rem'
                }}
              >
                <option value="auto">Auto (Smart Auto-detection)</option>
                <option value="local">Local Synthesizer (Built-in Offline / Free)</option>
                <option value="gemini">Google Gemini (Gemini 2.0 / 1.5 Flash)</option>
                <option value="openai">OpenAI (GPT-4o / GPT-4o-mini)</option>
                <option value="custom">Custom Endpoint (OmniRoute, vLLM, LM Studio)</option>
                <option value="ollama">Ollama (Local LLaMA 3)</option>
              </select>
            </div>

            {/* Model Name */}
            <div>
              <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 600, marginBottom: 6 }}>
                Model Identifier
              </label>
              <input
                type="text"
                placeholder="auto (or e.g. gemini-2.0-flash, gpt-4o-mini, kr/claude-sonnet-4.5)"
                value={formData.model_name || ''}
                onChange={(e) => setFormData({ ...formData, model_name: e.target.value })}
                style={{
                  width: '100%',
                  padding: '9px 12px',
                  borderRadius: 'var(--radius-sm)',
                  border: '1px solid var(--border-color)',
                  background: 'var(--panel-alt)',
                  color: 'var(--ink-primary)',
                  fontSize: '0.9rem'
                }}
              />
            </div>

            {/* API Key */}
            <div>
              <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 600, marginBottom: 6 }}>
                API Key (Optional for Local / OmniRoute)
              </label>
              <input
                type="password"
                placeholder="Paste Gemini or OpenAI key..."
                value={formData.api_key || ''}
                onChange={(e) => setFormData({ ...formData, api_key: e.target.value })}
                style={{
                  width: '100%',
                  padding: '9px 12px',
                  borderRadius: 'var(--radius-sm)',
                  border: '1px solid var(--border-color)',
                  background: 'var(--panel-alt)',
                  color: 'var(--ink-primary)',
                  fontSize: '0.9rem'
                }}
              />
            </div>

            {/* Custom Base URL */}
            <div>
              <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 600, marginBottom: 6 }}>
                Custom Endpoint Base URL (for Custom / OmniRoute / Ollama)
              </label>
              <input
                type="text"
                placeholder="http://localhost:20128/v1"
                value={formData.custom_base_url || ''}
                onChange={(e) => setFormData({ ...formData, custom_base_url: e.target.value })}
                style={{
                  width: '100%',
                  padding: '9px 12px',
                  borderRadius: 'var(--radius-sm)',
                  border: '1px solid var(--border-color)',
                  background: 'var(--panel-alt)',
                  color: 'var(--ink-primary)',
                  fontSize: '0.9rem'
                }}
              />
            </div>

            <hr style={{ border: 'none', borderTop: '1px solid var(--border-color)', margin: '4px 0' }} />

            {/* Retrieval Parameters */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 14 }}>
              <div>
                <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 600, marginBottom: 6 }}>
                  Top-K Retrieved Chunks: {formData.top_k}
                </label>
                <input
                  type="range"
                  min="1"
                  max="10"
                  value={formData.top_k || 3}
                  onChange={(e) => setFormData({ ...formData, top_k: parseInt(e.target.value, 10) })}
                  style={{ width: '100%', accentColor: 'var(--accent-color)' }}
                />
              </div>

              <div>
                <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 600, marginBottom: 6 }}>
                  Chunk Size: {formData.chunk_size} chars
                </label>
                <input
                  type="range"
                  min="300"
                  max="2000"
                  step="50"
                  value={formData.chunk_size || 800}
                  onChange={(e) => setFormData({ ...formData, chunk_size: parseInt(e.target.value, 10) })}
                  style={{ width: '100%', accentColor: 'var(--accent-color)' }}
                />
              </div>
            </div>

            <div>
              <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer', fontSize: '0.9rem' }}>
                <input
                  type="checkbox"
                  checked={formData.hybrid_search !== false}
                  onChange={(e) => setFormData({ ...formData, hybrid_search: e.target.checked })}
                  style={{ accentColor: 'var(--accent-color)' }}
                />
                <span style={{ fontWeight: 600 }}>Enable Hybrid Retrieval (Semantic Dense + Exact Keyword)</span>
              </label>
            </div>
          </div>

          <div className="modal-footer">
            <button type="button" className="btn-secondary" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="btn-primary" style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
              {saved ? <Check size={16} /> : null}
              <span>{saved ? 'Saved!' : 'Save Changes'}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
