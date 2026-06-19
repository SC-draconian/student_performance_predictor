const rows = [
  ['Accuracy', 'accuracy'],
  ['Precision', 'precision'],
  ['Recall', 'recall'],
  ['F1 Score', 'f1_score'],
]

export default function MetricTable({ metrics, source }) {
  return (
    <section className="panel metrics-panel" aria-labelledby="metrics-title">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Additional Metrics</p>
          <h2 id="metrics-title">Evaluation Summary</h2>
        </div>
        <span className="source-tag">{source === 'api' ? 'Live API' : 'Saved Metrics'}</span>
      </div>

      <table className="metrics-table">
        <thead>
          <tr>
            <th>Metric</th>
            <th>Value</th>
          </tr>
        </thead>
        <tbody>
          {rows.map(([label, key]) => (
            <tr key={key}>
              <td>{label}</td>
              <td>{Number(metrics?.[key] ?? 0).toFixed(1)}%</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}
