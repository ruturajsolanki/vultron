import Badge from '../Badge'

export default function UnderstandingStep({ data }) {
  if (!data) return null

  const complexityColor = { low: 'var(--success)', medium: 'var(--warning)', high: 'var(--danger)' }
  const urgencyColor = { low: 'var(--success)', medium: 'var(--warning)', high: 'var(--danger)' }

  return (
    <div>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: 12, marginBottom: 16 }}>
        <MetricBox label="Problem Type" value={data.problem_type.replace('_', ' ')} />
        <MetricBox label="Domain" value={data.domain} />
        <MetricBox label="Complexity" value={data.complexity} color={complexityColor[data.complexity]} />
        <MetricBox label="Urgency" value={data.urgency} color={urgencyColor[data.urgency]} />
        <MetricBox label="Scope" value={`${data.estimated_scope_days} days`} />
      </div>

      <div style={{ marginBottom: 12 }}>
        <span style={{ fontSize: 12, color: 'var(--text-muted)', display: 'block', marginBottom: 6 }}>Required Skills</span>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
          {data.required_skills.map((skill, i) => (
            <Badge key={i} text={skill.replace('_', ' ')} color="var(--accent)" />
          ))}
        </div>
      </div>

      <div>
        <span style={{ fontSize: 12, color: 'var(--text-muted)', display: 'block', marginBottom: 6 }}>Key Features</span>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
          {data.key_features.map((feat, i) => (
            <Badge key={i} text={feat.replace('_', ' ')} color="var(--purple)" />
          ))}
        </div>
      </div>

      {data.summary && (
        <p style={{ marginTop: 12, fontSize: 13, color: 'var(--text-secondary)', fontStyle: 'italic' }}>
          {data.summary}
        </p>
      )}
    </div>
  )
}

function MetricBox({ label, value, color }) {
  return (
    <div style={{
      padding: '10px 14px',
      background: 'var(--bg-secondary)',
      borderRadius: 'var(--radius-sm)',
      border: '1px solid var(--border)',
    }}>
      <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 4, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
        {label}
      </div>
      <div style={{ fontSize: 15, fontWeight: 600, color: color || 'var(--text-primary)', textTransform: 'capitalize' }}>
        {value}
      </div>
    </div>
  )
}
