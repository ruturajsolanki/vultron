import { useState, useEffect } from 'react'
import { Cpu } from 'lucide-react'

export default function ConfigBanner({ apiBase }) {
  const [config, setConfig] = useState(null)

  useEffect(() => {
    fetch(`${apiBase}/api/config`)
      .then(r => r.json())
      .then(setConfig)
      .catch(() => setConfig(null))
  }, [apiBase])

  if (!config) return null

  const providerColors = {
    groq: 'var(--success)',
    openai: 'var(--info)',
    mock: 'var(--warning)',
  }

  return (
    <div style={{
      display: 'flex',
      alignItems: 'center',
      gap: 8,
      padding: '10px 16px',
      background: 'var(--bg-card)',
      border: '1px solid var(--border)',
      borderRadius: 'var(--radius-sm)',
      marginBottom: 20,
      fontSize: 13,
    }}>
      <Cpu size={14} style={{ color: providerColors[config.llm_provider] || 'var(--text-secondary)' }} />
      <span style={{ color: 'var(--text-secondary)' }}>LLM Provider:</span>
      <span style={{
        color: providerColors[config.llm_provider] || 'var(--text-primary)',
        fontWeight: 600,
        textTransform: 'capitalize',
      }}>
        {config.llm_provider}
      </span>
      <span style={{ color: 'var(--text-muted)' }}>|</span>
      <span style={{ color: 'var(--text-secondary)' }}>Model:</span>
      <span style={{ color: 'var(--text-primary)', fontFamily: 'monospace', fontSize: 12 }}>
        {config.model}
      </span>
      {config.ai_enabled && (
        <span style={{
          marginLeft: 'auto',
          padding: '2px 8px',
          borderRadius: 4,
          background: 'rgba(52, 211, 153, 0.1)',
          color: 'var(--success)',
          fontSize: 11,
          fontWeight: 600,
        }}>
          AI ACTIVE
        </span>
      )}
    </div>
  )
}
