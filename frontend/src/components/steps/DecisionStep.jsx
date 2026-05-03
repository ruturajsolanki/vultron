import { Target, AlertTriangle } from 'lucide-react'

export default function DecisionStep({ data }) {
  if (!data) return null

  const modeConfig = {
    ai_agent: { label: 'AI Agent', color: 'var(--success)', desc: 'Fully automated AI execution' },
    human_team: { label: 'Human Team', color: 'var(--info)', desc: 'Expert human team delivery' },
    hybrid: { label: 'Hybrid', color: 'var(--purple)', desc: 'AI + Human collaboration' },
    reuse_existing: { label: 'Reuse Existing', color: 'var(--warning)', desc: 'Adapt existing solution' },
  }

  const mode = modeConfig[data.execution_mode] || { label: data.execution_mode, color: 'var(--text-primary)' }
  const confidence = Math.round(data.confidence_score * 100)

  return (
    <div>
      {/* Primary decision */}
      <div style={{
        padding: '20px',
        background: `${mode.color}08`,
        border: `1px solid ${mode.color}30`,
        borderRadius: 'var(--radius-sm)',
        marginBottom: 16,
        display: 'flex',
        alignItems: 'center',
        gap: 16,
      }}>
        <div style={{
          width: 52,
          height: 52,
          borderRadius: 12,
          background: `${mode.color}20`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}>
          <Target size={24} style={{ color: mode.color }} />
        </div>
        <div style={{ flex: 1 }}>
          <div style={{ fontSize: 18, fontWeight: 700, color: mode.color }}>{mode.label}</div>
          <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>{mode.desc}</div>
        </div>
        <div style={{ textAlign: 'right' }}>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Confidence</div>
          <div style={{ fontSize: 22, fontWeight: 700, color: confidence > 70 ? 'var(--success)' : 'var(--warning)' }}>
            {confidence}%
          </div>
        </div>
      </div>

      {/* Metrics */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))', gap: 10, marginBottom: 16 }}>
        <MetricCard label="Cost Estimate" value={`$${data.estimated_cost_usd.toLocaleString()}`} />
        <MetricCard label="Timeline" value={`${data.estimated_time_days} days`} />
        <MetricCard label="Project Type" value={data.project_type.toUpperCase()} />
        <MetricCard label="Reuse" value={`${Math.round(data.reuse_percentage * 100)}%`} />
      </div>

      {/* Reasoning */}
      <div style={{
        padding: '12px 16px',
        background: 'var(--bg-secondary)',
        borderRadius: 'var(--radius-sm)',
        borderLeft: `3px solid ${mode.color}`,
        marginBottom: 12,
      }}>
        <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 4, textTransform: 'uppercase' }}>Reasoning</div>
        <div style={{ fontSize: 13, color: 'var(--text-primary)' }}>{data.reasoning}</div>
      </div>

      {/* Risks */}
      {data.risk_factors && data.risk_factors.length > 0 && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
          {data.risk_factors.map((risk, i) => (
            <div key={i} style={{
              display: 'flex',
              alignItems: 'center',
              gap: 6,
              padding: '6px 10px',
              background: 'rgba(248, 113, 113, 0.08)',
              border: '1px solid rgba(248, 113, 113, 0.2)',
              borderRadius: 6,
              fontSize: 12,
              color: 'var(--danger)',
            }}>
              <AlertTriangle size={12} />
              {risk}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

function MetricCard({ label, value }) {
  return (
    <div style={{
      padding: '12px 14px',
      background: 'var(--bg-secondary)',
      borderRadius: 'var(--radius-sm)',
      border: '1px solid var(--border)',
      textAlign: 'center',
    }}>
      <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 4, textTransform: 'uppercase' }}>{label}</div>
      <div style={{ fontSize: 15, fontWeight: 700 }}>{value}</div>
    </div>
  )
}
