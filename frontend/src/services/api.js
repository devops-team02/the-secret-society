const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export async function checkBackendHealth() {
  const response = await fetch(`${API_URL}/api/health/`)
  if (!response.ok) {
    throw new Error('Backend error')
  }
  return response.json()
}
