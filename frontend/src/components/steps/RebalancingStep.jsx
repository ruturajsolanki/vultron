import { RefreshCw, CheckCircle } from 'lucide-react'

export default function RebalancingStep({ data }) {
  if (!data) {
    return (
      <div style={{
        display: 'flex',
        alignItems: 'center',
        gap: 10,
        padding: '16px',
        background: 'rgba(52, 211, 153, 0.06)',
        border: '1px solid rgba(52, 211, 153, 0.2)',
        borderRadius: 'var(--radius-sm)',
      }}>
        <CheckCircle size={18} style={{ color: 'var(--success)' }} />
        <span style={{ fontSize: 14, color: 'var(--success)' }}>No rebalancing needed — execution is on track</span>
      </div>
    )
  }

  return (
    <div>
      <div style={{
        display: 'flex',
        alignItems: 'center',
        gap: 10,
        padding: '12px 16px',
        background: 'rgba(251, 191, 36, 0.08)',
        border: '1px solid rgba(251, 191, 36, 0.2)',
        borderRadius: 'var(--radius-sm)',
        marginBottom: 16,
      }}>
        <RefreshCw size={16} style={{ color: 'var(--warning)' }} />
        <span style={{ fontSize: 13, color: 'var(--warning)', fontWeight: 600 }}>
          Trigger: {data.trigger.replace('_', ' ')}
        </span>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 8, marginBottom: 16 }}>
        {data.actions.map((action, i) => (
          <div key={i} style={{
            padding: '12px 16px',
            background: 'var(--bg-secondary)',
            border: '1px solid var(--border)',
            borderRadius: 'var(--radius-sm)',
            borderLeft: '3px solid var(--warning)',
          }}>
            <div style={{ fontSize: 12, color: 'var(--warning)', fontWeight: 600, marginBottom: 4, textTransform: 'uppercase' }}>
              {action.action_type.replace('_', ' ')}
            </div>
            <div style={{ fontSize: 13, color: 'var(--text-primary)' }}>{action.reasoning}</div>
            {action.old_resource && action.new_resource && (
              <div style={{ marginTop: 6, fontSize: 12, color: 'var(--text-muted)' }}>
                {action.old_resource} → <span style={{ color: 'var(--success)' }}>{action.new_resource}</span>
              </div>
            )}
          </div>
        ))}
      </div>

      {data.explanation && (
        <div style={{
          padding: '12px 16px',
          background: 'var(--bg-secondary)',
          borderRadius: 'var(--radius-sm)',
          fontSize: 13,
          color: 'var(--text-secondary)',
          whiteSpace: 'pre-line',
        }}>
          {data.explanation}
        </div>
      )}
    </div>
  )
}
