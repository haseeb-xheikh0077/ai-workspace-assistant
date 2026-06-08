const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const MAX_RETRIES = 2
const RETRY_BASE_DELAY_MS = 1000

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

export function isRetryableError(message = '') {
  const lower = message.toLowerCase()
  return (
    lower.includes('failed to fetch') ||
    lower.includes('network') ||
    lower.includes('timed out') ||
    lower.includes('timeout') ||
    lower.includes('cannot reach') ||
    lower.includes('502') ||
    lower.includes('504') ||
    lower.includes('429')
  )
}

async function withRetry(fn) {
  let lastError
  for (let attempt = 0; attempt <= MAX_RETRIES; attempt++) {
    try {
      return await fn()
    } catch (err) {
      lastError = err
      const canRetry =
        attempt < MAX_RETRIES && isRetryableError(err.message || '')
      if (!canRetry) throw err
      await sleep(RETRY_BASE_DELAY_MS * (attempt + 1))
    }
  }
  throw lastError
}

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

async function streamChatRequest(sessionId, message, callbacks) {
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
  let streamError = null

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
        streamError = new Error(event.message || 'Stream error')
        if (onError) onError(streamError)
      }
    })
  }

  buffer += decoder.decode()
  parseSseChunk(buffer + '\n', (event) => {
    if (event.type === 'done' && onDone) onDone(event.tokens_used ?? 0)
    else if (event.type === 'error') {
      streamError = new Error(event.message || 'Stream error')
      if (onError) onError(streamError)
    }
  })

  if (streamError) throw streamError
}

export const chatAPI = {
  /** Stream tokens via SSE; auto-retries transient network errors */
  async sendMessageStream(sessionId, message, callbacks = {}) {
    return withRetry(() => streamChatRequest(sessionId, message, callbacks))
  },

  /** Non-streaming fallback */
  sendMessage(sessionId, message, useRag = false) {
    return withRetry(() =>
      request('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          message,
          use_rag: useRag,
        }),
      }),
    )
  },

  healthCheck() {
    return request('/api/health')
  },

  getConfig() {
    return request('/api/config')
  },
}

export default chatAPI
