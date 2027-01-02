const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

const SAFE_METHODS = ['GET', 'HEAD', 'OPTIONS']

function getCookie(name) {
  const match = document.cookie.match(new RegExp(`(?:^|; )${name}=([^;]*)`))
  return match ? decodeURIComponent(match[1]) : null
}

async function csrfHeaders(method = 'GET') {
  if (SAFE_METHODS.includes(method.toUpperCase())) return {}
  if (!getCookie('csrftoken')) {
    await fetch(`${API_URL}/api/auth/csrf/`, { credentials: 'include' })
  }
  return { 'X-CSRFToken': getCookie('csrftoken') ?? '' }
}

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
    credentials: 'include',
    headers: { 'Content-Type': 'application/json', ...(await csrfHeaders('POST')) },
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

async function request(path, options = {}) {
  let response
  try {
    const csrf = await csrfHeaders(options.method)
    response = await fetch(`${API_URL}${path}`, {
      credentials: 'include',
      ...options,
      headers: { 'Content-Type': 'application/json', ...csrf, ...options.headers },
    })
  } catch {
    throw new Error('Could not reach the server. Please try again.')
  }
  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    const err = new Error(data.error || 'Request failed')
    err.status = response.status
    throw err
  }
  return data
}

export function loginUser({ email, password }) {
  return request('/api/auth/login/', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  })
}

export function logoutUser() {
  return request('/api/auth/logout/', { method: 'POST' })
}

export function getMe() {
  return request('/api/auth/me/')
}

export function updateProfile(fields) {
  return request('/api/auth/profile/', {
    method: 'PATCH',
    body: JSON.stringify(fields),
  })
}

export function updateDisplayName(displayName) {
  return updateProfile({ display_name: displayName })
}

export async function uploadAvatar(file) {
  const formData = new FormData()
  formData.append('avatar', file)

  let response
  try {
    response = await fetch(`${API_URL}/api/auth/avatar/`, {
      method: 'POST',
      credentials: 'include',
      headers: await csrfHeaders('POST'),
      body: formData,
    })
  } catch {
    throw new Error('Could not reach the server. Please try again.')
  }

  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    throw new Error(data.error || 'Failed to upload avatar.')
  }
  return data
}

export function deleteAvatar() {
  return request('/api/auth/avatar/', { method: 'DELETE' })
}

export function getMapEvents() {
  return request('/api/map/events/')
}

export function createMapEvent({ title, description, latitude, longitude, eventDate }) {
  return request('/api/map/events/', {
    method: 'POST',
    body: JSON.stringify({
      title,
      description,
      latitude,
      longitude,
      event_date: eventDate,
    }),
  })
}

export function updateMapEvent(id, { title, description, eventDate }) {
  return request(`/api/map/events/${id}/`, {
    method: 'PATCH',
    body: JSON.stringify({ title, description, event_date: eventDate }),
  })
}

export function deleteMapEvent(id) {
  return request(`/api/map/events/${id}/`, { method: 'DELETE' })
}

export function joinMapEvent(id) {
  return request(`/api/map/events/${id}/join/`, { method: 'POST' })
}

export function leaveMapEvent(id) {
  return request(`/api/map/events/${id}/leave/`, { method: 'DELETE' })
}

export function getEventParticipants(id) {
  return request(`/api/map/events/${id}/list-participant/`)
}
