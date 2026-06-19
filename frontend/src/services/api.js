import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 8000,
})

export async function fetchMetrics() {
  try {
    const response = await api.get('/metrics')
    return { data: response.data, source: 'api' }
  } catch {
    const response = await fetch('/model_metrics.json')
    if (!response.ok) {
      throw new Error('Unable to load model metrics.')
    }
    return { data: await response.json(), source: 'static' }
  }
}

export async function predictStudent(payload) {
  const response = await api.post('/predict', payload)
  return response.data
}

