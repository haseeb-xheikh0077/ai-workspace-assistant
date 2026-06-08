import { defineStore } from 'pinia'
import { ref } from 'vue'
import { chatAPI } from '../services/api'
import { validateMessage } from '../utils/validation'

export const useChatStore = defineStore('chat', () => {
  const messages = ref([])
  const sessionId = ref(null)
  const loading = ref(false)
  const streaming = ref(false)
  const error = ref(null)
  const canRetry = ref(false)
  const appConfig = ref(null)

  const addMessage = (role, content, meta = {}) => {
    const msg = {
      id: Date.now() + Math.random(),
      role,
      content,
      sources: meta.sources ?? null,
      tokensUsed: meta.tokensUsed ?? null,
      streaming: meta.streaming ?? false,
      failed: meta.failed ?? false,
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

  const streamAssistantReply = async (text) => {
    loading.value = true
    streaming.value = true
    error.value = null
    canRetry.value = false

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
      canRetry.value = true
      assistantMsg.failed = true
      assistantMsg.streaming = false
      assistantMsg.content =
        assistantMsg.content ||
        'Sorry, something went wrong. Please try again.'
      throw err
    } finally {
      loading.value = false
      streaming.value = false
    }
  }

  const sendMessage = async (userMessage) => {
    const validation = validateMessage(userMessage)
    if (!validation.ok) {
      error.value = validation.error
      canRetry.value = false
      return
    }

    if (loading.value) return

    addMessage('user', validation.text)

    try {
      await streamAssistantReply(validation.text)
    } catch {
      // error state already set in streamAssistantReply
    }
  }

  const retryLastMessage = async () => {
    if (loading.value || !canRetry.value) return

    const last = messages.value[messages.value.length - 1]
    if (!last || last.role !== 'assistant' || !last.failed) return

    const lastUser = [...messages.value].reverse().find((m) => m.role === 'user')
    if (!lastUser) return

    messages.value.pop()

    try {
      await streamAssistantReply(lastUser.content)
    } catch {
      // error state already set in streamAssistantReply
    }
  }

  const clearMessages = () => {
    if (loading.value) return
    messages.value = []
    sessionId.value = null
    error.value = null
    canRetry.value = false
  }

  const dismissError = () => {
    error.value = null
    canRetry.value = false
  }

  return {
    messages,
    sessionId,
    loading,
    streaming,
    error,
    canRetry,
    appConfig,
    loadConfig,
    sendMessage,
    retryLastMessage,
    clearMessages,
    dismissError,
  }
})
