const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, options)

  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    const detail = body.detail || response.statusText
    throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail))
  }

  return response.json()
}

export const chatAPI = {
  sendMessage(sessionId, message, useRag = false) {
    return request('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        session_id: sessionId,
        message,
        use_rag: useRag,
      }),
    })
  },

  healthCheck() {
    return request('/api/health')
  },

  getConfig() {
    return request('/api/config')
  },
}

export default chatAPI
