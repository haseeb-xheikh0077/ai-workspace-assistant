import { defineStore } from 'pinia'
import { ref } from 'vue'
import { chatAPI } from '../services/api'

export const useChatStore = defineStore('chat', () => {
  const messages = ref([])
  const sessionId = ref(null)
  const loading = ref(false)
  const error = ref(null)
  const appConfig = ref(null)

  const addMessage = (role, content, meta = {}) => {
    messages.value.push({
      id: Date.now() + Math.random(),
      role,
      content,
      sources: meta.sources ?? null,
      tokensUsed: meta.tokensUsed ?? null,
    })
  }

  const loadConfig = async () => {
    try {
      appConfig.value = await chatAPI.getConfig()
    } catch (err) {
      console.warn('Could not load app config:', err)
    }
  }

  const sendMessage = async (userMessage) => {
    const text = userMessage.trim()
    if (!text || loading.value) return

    addMessage('user', text)
    loading.value = true
    error.value = null

    try {
      const data = await chatAPI.sendMessage(sessionId.value, text)
      sessionId.value = data.session_id
      addMessage('assistant', data.message, {
        sources: data.sources,
        tokensUsed: data.tokens_used,
      })
    } catch (err) {
      error.value = err.message || 'Failed to send message'
      addMessage('assistant', 'Sorry, something went wrong. Please try again.')
    } finally {
      loading.value = false
    }
  }

  const clearMessages = () => {
    messages.value = []
    sessionId.value = null
    error.value = null
  }

  return {
    messages,
    sessionId,
    loading,
    error,
    appConfig,
    loadConfig,
    sendMessage,
    clearMessages,
  }
})
