import { FileText } from 'lucide-react'
import MetricRow from '../MetricRow'

export default function IngestionStep({ data }) {
  if (!data) return null

  return (
    <MetricRow metrics={[
      { label: 'Demand ID', value: data.demand_id, icon: FileText },
      { label: 'Word Count', value: data.word_count },
      { label: 'Source', value: data.source },
      { label: 'Ingested At', value: new Date(data.ingested_at).toLocaleTimeString() },
    ]} />
  )
}
