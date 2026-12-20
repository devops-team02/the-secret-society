const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

export async function checkBackendHealth() {
  const response = await fetch(`${API_URL}/api/health/`)
  if (!response.ok) {
    throw new Error('Backend error')
  }
  return response.json()
}

export async function registerUser({ email, password, displayName }) {
  const response = await fetch(`${API_URL}/api/auth/register/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password, display_name: displayName }),
  })
  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    const error = Array.isArray(data.error) ? data.error.join(' ') : data.error
    const err = new Error(error || 'Registration failed')
    err.code = data.code
    throw err
  }
  return data
}
