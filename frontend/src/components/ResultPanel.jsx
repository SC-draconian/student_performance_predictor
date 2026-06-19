import { AlertTriangle, CheckCircle2, Target } from 'lucide-react'

function riskClass(risk) {
  return String(risk || '').toLowerCase()
}

export default function ResultPanel({ result, error }) {
  return (
    <section className="panel result-panel" aria-labelledby="result-title">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Prediction Results</p>
          <h2 id="result-title">Student Outcome</h2>
        </div>
        <Target size={22} aria-hidden="true" />
      </div>

      {error ? (
        <div className="error-box">
          <AlertTriangle size={20} aria-hidden="true" />
          <span>{error}</span>
        </div>
      ) : null}

      {result ? (
        <div className="result-grid">
          <div className="score-ring" aria-label={`Predicted score ${result.predicted_score}`}>
            <span>{Number(result.predicted_score).toFixed(1)}</span>
            <small>Predicted Score</small>
          </div>
          <div className="result-details">
            <div>
              <span>Category</span>
              <strong>{result.performance_category}</strong>
            </div>
            <div>
              <span>Risk Level</span>
              <strong className={`risk ${riskClass(result.risk_level)}`}>{result.risk_level}</strong>
            </div>
            <div>
              <span>Model</span>
              <strong>{result.model}</strong>
            </div>
          </div>
        </div>
      ) : (
        <div className="empty-state">
          <CheckCircle2 size={22} aria-hidden="true" />
          <span>Ready for a student profile.</span>
        </div>
      )}
    </section>
  )
}

