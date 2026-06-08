import { defineStore } from 'pinia'
import { ref } from 'vue'
import { chatAPI } from '../services/api'

export const useChatStore = defineStore('chat', () => {
  const messages = ref([])
  const sessionId = ref(null)
  const loading = ref(false)
  const streaming = ref(false)
  const error = ref(null)
  const appConfig = ref(null)

  const addMessage = (role, content, meta = {}) => {
    const msg = {
      id: Date.now() + Math.random(),
      role,
      content,
      sources: meta.sources ?? null,
      tokensUsed: meta.tokensUsed ?? null,
      streaming: meta.streaming ?? false,
    }
    messages.value.push(msg)
    return msg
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
    streaming.value = true
    error.value = null

    const assistantMsg = addMessage('assistant', '', { streaming: true })

    try {
      await chatAPI.sendMessageStream(sessionId.value, text, {
        onSession: (id) => {
          sessionId.value = id
        },
        onToken: (token) => {
          assistantMsg.content += token
        },
        onDone: (tokensUsed) => {
          assistantMsg.streaming = false
          assistantMsg.tokensUsed = tokensUsed
        },
        onError: (err) => {
          throw err
        },
      })
    } catch (err) {
      error.value = err.message || 'Failed to send message'
      assistantMsg.content =
        assistantMsg.content ||
        'Sorry, something went wrong. Please try again.'
      assistantMsg.streaming = false
    } finally {
      loading.value = false
      streaming.value = false
    }
  }

  const clearMessages = () => {
    if (loading.value) return
    messages.value = []
    sessionId.value = null
    error.value = null
  }

  const dismissError = () => {
    error.value = null
  }

  return {
    messages,
    sessionId,
    loading,
    streaming,
    error,
    appConfig,
    loadConfig,
    sendMessage,
    clearMessages,
    dismissError,
  }
})
