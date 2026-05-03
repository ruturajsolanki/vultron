import { useState } from 'react'
import { Send, Sparkles } from 'lucide-react'

export default function DemandInput({ onSubmit, loading, samples }) {
  const [text, setText] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (text.trim() && !loading) {
      onSubmit(text.trim())
    }
  }

  const handleSample = (sample) => {
    setText(sample)
  }

  return (
    <div style={{ marginBottom: 32 }}>
      <form onSubmit={handleSubmit}>
        <label style={{
          display: 'block',
          fontSize: 14,
          fontWeight: 600,
          color: 'var(--text-secondary)',
          marginBottom: 8,
        }}>
          Enter demand requirement
        </label>
        <div style={{ display: 'flex', gap: 10 }}>
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="e.g. Client needs an AI chatbot for banking support with fraud detection capabilities"
            disabled={loading}
            rows={3}
            style={{
              flex: 1,
              padding: '14px 16px',
              background: 'var(--bg-card)',
              border: '1px solid var(--border)',
              borderRadius: 'var(--radius-sm)',
              color: 'var(--text-primary)',
              fontSize: 14,
              resize: 'vertical',
              outline: 'none',
              transition: 'border-color 0.2s',
            }}
            onFocus={(e) => e.target.style.borderColor = 'var(--border-active)'}
            onBlur={(e) => e.target.style.borderColor = 'var(--border)'}
          />
          <button
            type="submit"
            disabled={!text.trim() || loading}
            style={{
              padding: '14px 24px',
              background: loading ? 'var(--bg-card)' : 'var(--accent)',
              color: loading ? 'var(--text-muted)' : 'white',
              borderRadius: 'var(--radius-sm)',
              fontWeight: 600,
              fontSize: 14,
              display: 'flex',
              alignItems: 'center',
              gap: 8,
              opacity: (!text.trim() || loading) ? 0.5 : 1,
              transition: 'all 0.2s',
              alignSelf: 'flex-start',
              minHeight: 48,
            }}
          >
            {loading ? (
              <>
                <div className="spinner" style={{
                  width: 16, height: 16, border: '2px solid var(--text-muted)',
                  borderTopColor: 'var(--accent)', borderRadius: '50%',
                  animation: 'spin 0.8s linear infinite',
                }} />
                Processing
              </>
            ) : (
              <>
                <Send size={16} />
                Run Pipeline
              </>
            )}
          </button>
        </div>
      </form>

      <div style={{ marginTop: 14 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 8 }}>
          <Sparkles size={12} style={{ color: 'var(--purple)' }} />
          <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>Sample demands</span>
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
          {samples.map((sample, i) => (
            <button
              key={i}
              onClick={() => handleSample(sample)}
              disabled={loading}
              style={{
                padding: '6px 12px',
                background: 'var(--bg-secondary)',
                border: '1px solid var(--border)',
                borderRadius: 20,
                color: 'var(--text-secondary)',
                fontSize: 12,
                transition: 'all 0.2s',
              }}
              onMouseEnter={(e) => {
                e.target.style.borderColor = 'var(--accent)'
                e.target.style.color = 'var(--text-primary)'
              }}
              onMouseLeave={(e) => {
                e.target.style.borderColor = 'var(--border)'
                e.target.style.color = 'var(--text-secondary)'
              }}
            >
              {sample}
            </button>
          ))}
        </div>
      </div>

      <style>{`
        @keyframes spin {
          to { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  )
}
