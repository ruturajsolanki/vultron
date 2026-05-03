export default function ExecutionStep({ data }) {
  if (!data) return null

  const statusConfig = {
    completed: { color: 'var(--success)', label: 'Done' },
    in_progress: { color: 'var(--info)', label: 'Active' },
    delayed: { color: 'var(--danger)', label: 'Delayed' },
    pending: { color: 'var(--text-muted)', label: 'Pending' },
    reassigned: { color: 'var(--warning)', label: 'Reassigned' },
  }

  return (
    <div>
      {/* Overall progress */}
      <div style={{ marginBottom: 20 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
          <span style={{ fontSize: 13, color: 'var(--text-secondary)' }}>
            Overall Progress — Day {data.elapsed_days}
          </span>
          <span style={{ fontSize: 18, fontWeight: 700 }}>{data.overall_progress_pct.toFixed(1)}%</span>
        </div>
        <div style={{
          height: 8,
          background: 'var(--bg-secondary)',
          borderRadius: 4,
          overflow: 'hidden',
        }}>
          <div style={{
            height: '100%',
            width: `${data.overall_progress_pct}%`,
            background: data.is_delayed
              ? 'linear-gradient(90deg, var(--success), var(--warning))'
              : 'linear-gradient(90deg, var(--accent), var(--success))',
            borderRadius: 4,
            transition: 'width 0.5s ease-out',
          }} />
        </div>
      </div>

      {data.is_delayed && (
        <div style={{
          padding: '10px 14px',
          background: 'rgba(248, 113, 113, 0.08)',
          border: '1px solid rgba(248, 113, 113, 0.2)',
          borderRadius: 'var(--radius-sm)',
          fontSize: 13,
          color: 'var(--danger)',
          marginBottom: 16,
        }}>
          ⚠️ {data.delay_reason}
        </div>
      )}

      {/* Tasks */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
        {data.tasks.map((task, i) => {
          const status = statusConfig[task.status] || statusConfig.pending
          return (
            <div key={i} style={{
              display: 'flex',
              alignItems: 'center',
              gap: 12,
              padding: '10px 14px',
              background: 'var(--bg-secondary)',
              borderRadius: 'var(--radius-sm)',
              border: task.status === 'delayed' ? '1px solid rgba(248, 113, 113, 0.3)' : '1px solid transparent',
            }}>
              <div style={{
                width: 8,
                height: 8,
                borderRadius: '50%',
                background: status.color,
                flexShrink: 0,
              }} />
              <div style={{ flex: 1, minWidth: 0 }}>
                <div style={{ fontSize: 13, fontWeight: 500, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                  {task.name}
                </div>
              </div>
              <div style={{ fontSize: 11, color: 'var(--text-muted)', flexShrink: 0 }}>
                {task.assigned_to}
              </div>
              <div style={{ width: 80, flexShrink: 0 }}>
                <div style={{
                  height: 4,
                  background: 'var(--bg-primary)',
                  borderRadius: 2,
                  overflow: 'hidden',
                }}>
                  <div style={{
                    height: '100%',
                    width: `${task.progress_pct}%`,
                    background: status.color,
                    borderRadius: 2,
                  }} />
                </div>
              </div>
              <span style={{ fontSize: 12, fontWeight: 600, color: status.color, width: 40, textAlign: 'right' }}>
                {Math.round(task.progress_pct)}%
              </span>
            </div>
          )
        })}
      </div>
    </div>
  )
}
