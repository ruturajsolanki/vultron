import { MessageSquare } from 'lucide-react'

export default function ExplanationStep({ data }) {
  if (!data) return null

  return (
    <div style={{
      padding: '20px',
      background: 'linear-gradient(135deg, rgba(79, 110, 247, 0.05), rgba(167, 139, 250, 0.05))',
      border: '1px solid rgba(79, 110, 247, 0.2)',
      borderRadius: 'var(--radius-sm)',
      position: 'relative',
    }}>
      <div style={{
        position: 'absolute',
        top: 16,
        right: 16,
        opacity: 0.3,
      }}>
        <MessageSquare size={24} style={{ color: 'var(--accent)' }} />
      </div>
      <div style={{
        fontSize: 14,
        lineHeight: 1.7,
        color: 'var(--text-primary)',
        whiteSpace: 'pre-line',
      }}>
        {data}
      </div>
    </div>
  )
}
