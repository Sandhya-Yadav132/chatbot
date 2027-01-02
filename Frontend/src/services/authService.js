const API_BASE_URL = import.meta.env.VITE_API_BASE_URL

function getApiUrl(path) {
  if (!API_BASE_URL) {
    throw new Error('API URL is not configured. Set VITE_API_BASE_URL in your environment file.')
  }
  return `${API_BASE_URL.replace(/\/$/, '')}${path}`
}

async function readError(response) {
  let payload
  try {
    payload = await response.json()
  } catch {
    return `Request failed (${response.status}). Please try again.`
  }

  const detail = payload?.detail ?? payload?.message
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg).filter(Boolean).join(' ') || 'Please check your details and try again.'
  }
  return `Request failed (${response.status}). Please try again.`
}

export async function signup({ name, email, password }) {
  let response
  try {
    response = await fetch(getApiUrl('/signup'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ name, email, password }),
    })
  } catch {
    throw new Error('Could not reach the signup service. Check your connection and try again.')
  }

  if (!response.ok) throw new Error(await readError(response))
  return response.json()
}

export async function login({ email, password }) {
  let response
  try {
    response = await fetch(getApiUrl('/login'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ email, password }),
    })
  } catch (error) {
    if (error instanceof TypeError) {
      throw new Error('Could not reach the login service. Check your connection and try again.')
    }
    throw error
  }

  if (!response.ok) throw new Error(await readError(response))
  return response.json()
}
