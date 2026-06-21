import { useEffect, useMemo, useState } from 'react'
import { Activity, BrainCircuit, RefreshCw } from 'lucide-react'
import EvaluationChart from './components/EvaluationChart.jsx'
import MetricTable from './components/MetricTable.jsx'
import PipelineFlow from './components/PipelineFlow.jsx'
import PredictionForm from './components/PredictionForm.jsx'
import ResultPanel from './components/ResultPanel.jsx'
import { fetchMetrics, predictStudent } from './services/api.js'

const initialForm = {
  attendance_rate: 88,
  study_hours_per_week: 12,
  assignments_score: 84,
  class_participation: 8,
  gpa: 0.85,
  quiz_average: 82,
}

function coercePayload(values) {
  return Object.fromEntries(Object.entries(values).map(([key, value]) => [key, Number(value)]))
}

export default function App() {
  const [formValues, setFormValues] = useState(initialForm)
  const [metrics, setMetrics] = useState(null)
  const [metricsSource, setMetricsSource] = useState('static')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    fetchMetrics()
      .then(({ data, source }) => {
        setMetrics(data)
        setMetricsSource(source)
      })
      .catch(() => {
        setError('Metrics are unavailable. Train the model first.')
      })
  }, [])

  const modelMeta = useMemo(() => {
    if (!metrics) {
      return 'Random Forest'
    }
    return `${metrics.model} · ${metrics.dataset_rows} records`
  }, [metrics])

  function handleChange(key, value) {
    setFormValues((current) => ({ ...current, [key]: value }))
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setLoading(true)
    setError('')

    try {
      const prediction = await predictStudent(coercePayload(formValues))
      setResult(prediction)
    } catch {
      setError('API request failed. Start the FastAPI server and try again.')
    } finally {
      setLoading(false)
    }
  }

  function resetSample() {
    setFormValues(initialForm)
    setResult(null)
    setError('')
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand-lockup">
          <div className="brand-mark">
            <BrainCircuit size={24} aria-hidden="true" />
          </div>
          <div>
            <h1>Student Performance Predictor</h1>
            <p>{modelMeta}</p>
          </div>
        </div>
        <button className="ghost-button" type="button" onClick={resetSample}>
          <RefreshCw size={17} aria-hidden="true" />
          <span>Sample</span>
        </button>
      </header>

      <section className="hero-band" aria-label="Model status">
        <div>
          <p className="eyebrow">Single-Model AI</p>
          <h2>Offline-trained Random Forest, deployed for inference only.</h2>
        </div>
        <div className="health-chip">
          <Activity size={17} aria-hidden="true" />
          <span>{metricsSource === 'api' ? 'API Connected' : 'Static Metrics'}</span>
        </div>
      </section>

      <section className="workspace-grid">
        <PredictionForm values={formValues} onChange={handleChange} onSubmit={handleSubmit} loading={loading} />
        <ResultPanel result={result} error={error} />
      </section>

      <section className="analytics-grid">
        <EvaluationChart metrics={metrics} />
        <MetricTable metrics={metrics} source={metricsSource} />
      </section>

      <PipelineFlow />
    </main>
  )
}

