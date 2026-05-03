export default function MetricRow({ metrics }) {
  return (
    <div style={{ display: 'grid', gridTemplateColumns: `repeat(${Math.min(metrics.length, 4)}, 1fr)`, gap: 10 }}>
      {metrics.map((m, i) => (
        <div key={i} style={{
          padding: '10px 14px',
          background: 'var(--bg-secondary)',
          borderRadius: 'var(--radius-sm)',
          border: '1px solid var(--border)',
        }}>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 4, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            {m.label}
          </div>
          <div style={{ fontSize: 14, fontWeight: 600, fontFamily: 'monospace' }}>
            {m.value}
          </div>
        </div>
      ))}
    </div>
  )
}
