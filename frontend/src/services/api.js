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

function parseSseChunk(buffer, onEvent) {
  const lines = buffer.split('\n')
  const remaining = lines.pop() ?? ''

  for (const line of lines) {
    if (!line.startsWith('data: ')) continue
    try {
      onEvent(JSON.parse(line.slice(6)))
    } catch (e) {
      console.warn('Invalid SSE JSON:', line)
    }
  }

  return remaining
}

export const chatAPI = {
  /** Stream tokens via SSE; callbacks fire as events arrive */
  async sendMessageStream(sessionId, message, callbacks = {}) {
    const { onSession, onToken, onDone, onError } = callbacks

    const response = await fetch(`${API_BASE_URL}/api/chat/stream`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        session_id: sessionId,
        message,
        use_rag: false,
      }),
    })

    if (!response.ok) {
      const body = await response.json().catch(() => ({}))
      const detail = body.detail || response.statusText
      throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail))
    }

    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })
      buffer = parseSseChunk(buffer, (event) => {
        if (event.type === 'session' && onSession) {
          onSession(event.session_id)
        } else if (event.type === 'token' && onToken) {
          onToken(event.content)
        } else if (event.type === 'done' && onDone) {
          onDone(event.tokens_used ?? 0)
        } else if (event.type === 'error') {
          const err = new Error(event.message || 'Stream error')
          if (onError) onError(err)
          else throw err
        }
      })
    }

    buffer += decoder.decode()
    parseSseChunk(buffer + '\n', (event) => {
      if (event.type === 'done' && onDone) onDone(event.tokens_used ?? 0)
      else if (event.type === 'error') {
        const err = new Error(event.message || 'Stream error')
        if (onError) onError(err)
      }
    })
  },

  /** Non-streaming fallback */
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
