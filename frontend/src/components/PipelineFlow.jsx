import { ArrowDown, Database, LineChart, MonitorCheck, Network, Scale, Server, Sparkles } from 'lucide-react'

const steps = [
  { label: 'Student Dataset', icon: Database },
  { label: 'Data Cleaning', icon: Sparkles },
  { label: 'Feature Scaling', icon: Scale },
  { label: 'Random Forest Training', icon: Network },
  { label: 'Model Evaluation', icon: LineChart },
  { label: 'Python API', icon: Server },
  { label: 'React Website', icon: MonitorCheck },
]

export default function PipelineFlow() {
  return (
    <section className="pipeline-panel" aria-label="Project flow">
      {steps.map((step, index) => {
        const Icon = step.icon
        return (
          <div className="flow-item" key={step.label}>
            <div className="flow-node">
              <Icon size={18} aria-hidden="true" />
              <span>{step.label}</span>
            </div>
            {index < steps.length - 1 ? <ArrowDown className="flow-arrow" size={18} aria-hidden="true" /> : null}
          </div>
        )
      })}
      <div className="flow-result">Student Prediction Results</div>
    </section>
  )
}

