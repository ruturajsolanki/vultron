import StepCard from './StepCard'
import IngestionStep from './steps/IngestionStep'
import UnderstandingStep from './steps/UnderstandingStep'
import ReuseStep from './steps/ReuseStep'
import DecisionStep from './steps/DecisionStep'
import AllocationStep from './steps/AllocationStep'
import ExecutionStep from './steps/ExecutionStep'
import RebalancingStep from './steps/RebalancingStep'
import ExplanationStep from './steps/ExplanationStep'

export default function PipelineResults({ results, visibleStep }) {
  const steps = [
    { key: 'ingestion', num: 1, title: 'Demand Ingestion', component: IngestionStep },
    { key: 'understanding', num: 2, title: 'AI Understanding', component: UnderstandingStep },
    { key: 'reuse_analysis', num: 3, title: 'Reuse Analysis', component: ReuseStep },
    { key: 'decision', num: 4, title: 'Execution Decision', component: DecisionStep },
    { key: 'allocation', num: 5, title: 'Resource Allocation', component: AllocationStep },
    { key: 'execution', num: 6, title: 'Execution Simulation', component: ExecutionStep },
    { key: 'rebalancing', num: 7, title: 'Monitoring & Rebalancing', component: RebalancingStep },
    { key: 'explanation', num: 8, title: 'Final Explanation', component: ExplanationStep },
  ]

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
      {steps.map((step, idx) => {
        if (idx >= visibleStep) return null
        const StepComponent = step.component
        return (
          <StepCard key={step.key} number={step.num} title={step.title}>
            <StepComponent data={results[step.key]} />
          </StepCard>
        )
      })}
    </div>
  )
}
