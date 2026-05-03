import { Database, RefreshCw } from 'lucide-react'

export default function ReuseStep({ data }) {
  if (!data) return null

  const score = data.best_reuse_score
  const scoreColor = score > 0.7 ? 'var(--success)' : score > 0.4 ? 'var(--warning)' : 'var(--text-secondary)'

  return (
    <div>
      <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 16 }}>
        <div style={{
          width: 56,
          height: 56,
          borderRadius: '50%',
          border: `3px solid ${scoreColor}`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          flexDirection: 'column',
        }}>
          <span style={{ fontSize: 16, fontWeight: 700, color: scoreColor }}>{Math.round(score * 100)}%</span>
        </div>
        <div>
          <div style={{ fontSize: 14, fontWeight: 600 }}>Best Reuse Score</div>
          <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
            {score > 0.7 ? 'High reuse potential - existing solution found' :
             score > 0.4 ? 'Partial reuse - some components available' :
             'Low reuse - mostly new development needed'}
          </div>
        </div>
      </div>

      {data.similar_projects && data.similar_projects.length > 0 && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
          <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>Similar Past Projects</span>
          {data.similar_projects.map((proj, i) => (
            <div key={i} style={{
              padding: '12px 14px',
              background: 'var(--bg-secondary)',
              border: '1px solid var(--border)',
              borderRadius: 'var(--radius-sm)',
              display: 'flex',
              alignItems: 'flex-start',
              gap: 12,
            }}>
              <div style={{
                width: 36,
                height: 36,
                borderRadius: 8,
                background: `${scoreColor}15`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                flexShrink: 0,
              }}>
                <Database size={16} style={{ color: scoreColor }} />
              </div>
              <div style={{ flex: 1 }}>
                <div style={{ fontSize: 13, fontWeight: 500, marginBottom: 4 }}>{proj.description}</div>
                <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                  <span style={{ fontSize: 11, color: 'var(--text-muted)' }}>
                    Match: <strong style={{ color: scoreColor }}>{Math.round(proj.similarity * 100)}%</strong>
                  </span>
                  <span style={{ fontSize: 11, color: 'var(--text-muted)' }}>Domain: {proj.domain}</span>
                </div>
                {proj.reuse_components && proj.reuse_components.length > 0 && (
                  <div style={{ marginTop: 6, display: 'flex', flexWrap: 'wrap', gap: 4 }}>
                    {proj.reuse_components.map((comp, j) => (
                      <span key={j} style={{
                        padding: '2px 8px',
                        borderRadius: 4,
                        background: 'rgba(167, 139, 250, 0.1)',
                        color: 'var(--purple)',
                        fontSize: 11,
                      }}>
                        {comp.replace('_', ' ')}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
