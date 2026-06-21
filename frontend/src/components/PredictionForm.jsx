import { Loader2, Wand2 } from 'lucide-react'

const fields = [
  {
    key: 'attendance_rate',
    label: 'Attendance Rate',
    suffix: '%',
    min: 0,
    max: 100,
    step: 1,
  },
  {
    key: 'study_hours_per_week',
    label: 'Study Hours',
    suffix: '/ week',
    min: 0,
    max: 40,
    step: 0.5,
  },
  {
    key: 'assignments_score',
    label: 'Assignments Score',
    suffix: '%',
    min: 0,
    max: 100,
    step: 1,
  },
  {
    key: 'class_participation',
    label: 'Participation',
    suffix: '/ 10',
    min: 1,
    max: 10,
    step: 0.5,
  },
  {
    key: 'gpa',
    label: 'GPA',
    suffix: '/ 1.0',
    min: 0,
    max: 1.0,
    step: 0.01,
  },
  {
    key: 'quiz_average',
    label: 'Quiz Average',
    suffix: '%',
    min: 0,
    max: 100,
    step: 1,
  },
]

export default function PredictionForm({ values, onChange, onSubmit, loading }) {
  return (
    <section className="panel form-panel" aria-labelledby="prediction-title">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Inference</p>
          <h2 id="prediction-title">Student Profile</h2>
        </div>
      </div>

      <form onSubmit={onSubmit} className="prediction-form">
        {fields.map((field) => (
          <label className="field" key={field.key}>
            <span>{field.label}</span>
            <div className="input-shell">
              <input
                type="number"
                min={field.min}
                max={field.max}
                step={field.step}
                value={values[field.key]}
                onChange={(event) => onChange(field.key, event.target.value)}
                required
              />
              <small>{field.suffix}</small>
            </div>
          </label>
        ))}

        <button className="primary-button" type="submit" disabled={loading}>
          {loading ? <Loader2 className="spin" size={18} aria-hidden="true" /> : <Wand2 size={18} aria-hidden="true" />}
          <span>{loading ? 'Predicting' : 'Predict Performance'}</span>
        </button>
      </form>
    </section>
  )
}

