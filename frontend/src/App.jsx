import { useState } from 'react'
import Header from './components/Header'
import DemandInput from './components/DemandInput'
import PipelineResults from './components/PipelineResults'
import ConfigBanner from './components/ConfigBanner'

const API_BASE = import.meta.env.VITE_API_URL || ''

const SAMPLE_DEMANDS = [
  "Build fraud detection AI for banking",
  "Create internal HR chatbot",
  "Automate invoice processing using AI",
  "Customer support chatbot with multilingual support",
  "Real-time analytics dashboard for e-commerce sales",
  "Insurance claim processing automation with document classification",
]

export default function App() {
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [currentStep, setCurrentStep] = useState(-1)

  const runPipeline = async (demandText) => {
    setLoading(true)
    setError(null)
    setResults(null)
    setCurrentStep(0)

    try {
      const res = await fetch(`${API_BASE}/api/pipeline/steps`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: demandText, simulate_days: 5 }),
      })

      if (!res.ok) {
        throw new Error(`API error: ${res.status}`)
      }

      const data = await res.json()
      
      // Animate steps appearing one by one
      const steps = ['ingestion', 'understanding', 'reuse_analysis', 'decision', 'allocation', 'execution', 'rebalancing', 'explanation']
      for (let i = 0; i < steps.length; i++) {
        await new Promise(r => setTimeout(r, 300))
        setCurrentStep(i + 1)
      }

      setResults(data)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Header />
      <main style={{ flex: 1, maxWidth: 1200, margin: '0 auto', padding: '24px 20px', width: '100%' }}>
        <ConfigBanner apiBase={API_BASE} />
        <DemandInput
          onSubmit={runPipeline}
          loading={loading}
          samples={SAMPLE_DEMANDS}
        />
        {error && (
          <div style={{
            marginTop: 20,
            padding: '16px 20px',
            background: 'rgba(248, 113, 113, 0.1)',
            border: '1px solid rgba(248, 113, 113, 0.3)',
            borderRadius: 'var(--radius-sm)',
            color: 'var(--danger)',
          }}>
            {error}
          </div>
        )}
        {results && (
          <PipelineResults results={results} visibleStep={currentStep} />
        )}
      </main>
    </div>
  )
}
