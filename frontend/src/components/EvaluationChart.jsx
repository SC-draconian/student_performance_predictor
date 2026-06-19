export default function EvaluationChart({ metrics }) {
  const accuracy = Number(metrics?.accuracy ?? 0)
  const benchmark = Number(metrics?.benchmark ?? 80)
  const clampedAccuracy = Math.max(70, Math.min(100, accuracy))
  const clampedBenchmark = Math.max(70, Math.min(100, benchmark))
  const accuracyHeight = ((clampedAccuracy - 70) / 30) * 100
  const benchmarkPosition = ((clampedBenchmark - 70) / 30) * 100

  return (
    <section className="panel evaluation-panel" aria-labelledby="evaluation-title">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Model Evaluation</p>
          <h2 id="evaluation-title">Random Forest Accuracy</h2>
        </div>
        <span className="status-pill">{accuracy.toFixed(1)}%</span>
      </div>

      <div className="chart" role="img" aria-label={`Random Forest accuracy ${accuracy.toFixed(1)} percent`}>
        <div className="chart-axis">
          {[100, 95, 90, 85, 80, 75, 70].map((value) => (
            <span key={value}>{value}</span>
          ))}
        </div>
        <div className="chart-plot">
          <div className="benchmark-line" style={{ bottom: `${benchmarkPosition}%` }}>
            <span>Benchmark</span>
          </div>
          <div className="bar-wrap">
            <div className="bar" style={{ height: `${accuracyHeight}%` }}>
              <span>{accuracy.toFixed(1)}%</span>
            </div>
            <strong>Random Forest</strong>
          </div>
        </div>
      </div>
    </section>
  )
}

