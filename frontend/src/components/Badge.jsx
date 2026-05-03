export default function Badge({ text, color = 'var(--accent)' }) {
  return (
    <span style={{
      padding: '3px 10px',
      borderRadius: 12,
      background: `${color}15`,
      color: color,
      fontSize: 12,
      fontWeight: 500,
      textTransform: 'capitalize',
    }}>
      {text}
    </span>
  )
}
