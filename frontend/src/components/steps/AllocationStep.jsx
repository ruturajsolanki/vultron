import { Users, Bot } from 'lucide-react'

export default function AllocationStep({ data }) {
  if (!data) return null

  return (
    <div>
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        marginBottom: 16,
        padding: '12px 16px',
        background: 'var(--bg-secondary)',
        borderRadius: 'var(--radius-sm)',
      }}>
        <span style={{ fontSize: 13, color: 'var(--text-secondary)' }}>Daily Burn Rate</span>
        <span style={{ fontSize: 18, fontWeight: 700, color: 'var(--success)' }}>
          ${data.total_daily_cost.toLocaleString()}/day
        </span>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
        {data.team.map((resource, i) => {
          const isAI = resource.resource_type.includes('agent')
          return (
            <div key={i} style={{
              padding: '12px 16px',
              background: 'var(--bg-secondary)',
              border: '1px solid var(--border)',
              borderRadius: 'var(--radius-sm)',
              display: 'flex',
              alignItems: 'center',
              gap: 12,
            }}>
              <div style={{
                width: 36,
                height: 36,
                borderRadius: 8,
                background: isAI ? 'rgba(167, 139, 250, 0.15)' : 'rgba(96, 165, 250, 0.15)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}>
                {isAI ? <Bot size={18} style={{ color: 'var(--purple)' }} /> : <Users size={18} style={{ color: 'var(--info)' }} />}
              </div>
              <div style={{ flex: 1 }}>
                <div style={{ fontSize: 14, fontWeight: 500 }}>{resource.name}</div>
                <div style={{ fontSize: 12, color: 'var(--text-muted)', textTransform: 'capitalize' }}>
                  {resource.resource_type.replace(/_/g, ' ')}
                </div>
              </div>
              <div style={{ textAlign: 'right' }}>
                <div style={{ fontSize: 13, fontWeight: 600 }}>{Math.round(resource.allocation_percentage * 100)}%</div>
                <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>${resource.cost_per_day}/day</div>
              </div>
            </div>
          )
        })}
      </div>

      {data.allocation_reasoning && (
        <p style={{ marginTop: 12, fontSize: 12, color: 'var(--text-secondary)', fontStyle: 'italic' }}>
          {data.allocation_reasoning}
        </p>
      )}
    </div>
  )
}
