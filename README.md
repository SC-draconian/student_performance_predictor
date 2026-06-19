# Student Performance Predictor

React website plus a Python AI engine for student performance prediction. The model is trained offline with a single Random Forest and served for inference only.

## Flow

```text
Student Dataset
      ↓
Data Cleaning
      ↓
Feature Scaling / Encoding
      ↓
Random Forest Training
      ↓
Model Evaluation
      ↓
Save Model (.pkl)
      ↓
Python API
      ↓
React Website
      ↓
Student Prediction Results
```

## Project Structure

```text
backend/        FastAPI inference API
dataset/        Generated student dataset CSV
frontend/       React + Vite website
models/         Saved Random Forest .pkl and metrics
training/       Offline model training pipeline
visualization/  Optional Matplotlib chart export
```

## Run Locally

From this folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
python training\train_model.py
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

In another terminal:

```powershell
cd frontend
npm install
npm run dev -- --host 127.0.0.1
```

Open `http://127.0.0.1:5173`.

## API

`POST /predict`

```json
{
  "attendance_rate": 88,
  "study_hours_per_week": 12,
  "assignments_score": 84,
  "class_participation": 8,
  "gpa": 3.4,
  "quiz_average": 82
}
```

Response:

```json
{
  "predicted_score": 86.4,
  "performance_category": "Excellent",
  "risk_level": "Low",
  "model": "Random Forest"
}
```

## Notes

- The model artifact is saved at `models/random_forest.pkl`.
- The React chart reads actual metrics from the API and falls back to `frontend/public/model_metrics.json`.
- Input validation is handled in both the React form and FastAPI schema.

# student_performance_predictor
