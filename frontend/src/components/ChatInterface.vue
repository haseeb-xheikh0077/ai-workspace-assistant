<template>
  <div class="chat-interface">
    <header class="chat-header">
      <div class="header-main">
        <h2>Haseeb's AI Workspace Assistant</h2>
        <p v-if="chatStore.appConfig" class="model-hint">
          Model: {{ chatStore.appConfig.model }}
          <span v-if="!chatStore.appConfig.api_key_configured" class="warn">
            · API key not configured
          </span>
        </p>
        <p v-if="chatStore.sessionId" class="session-hint">
          Session active
        </p>
      </div>
      <button
        v-if="chatStore.messages.length"
        type="button"
        class="clear-btn"
        :disabled="chatStore.loading"
        @click="handleClear"
      >
        Clear chat
      </button>
    </header>

    <div v-if="chatStore.error" class="error-banner" role="alert">
      <span>{{ chatStore.error }}</span>
      <div class="error-actions">
        <button
          v-if="chatStore.canRetry"
          type="button"
          class="retry-btn"
          :disabled="chatStore.loading"
          @click="chatStore.retryLastMessage()"
        >
          Retry
        </button>
        <button
          type="button"
          class="error-dismiss"
          aria-label="Dismiss error"
          @click="chatStore.dismissError()"
        >
          ×
        </button>
      </div>
    </div>

    <div class="chat-messages" ref="messagesEl" @scroll="onMessagesScroll">
      <div v-if="!chatStore.messages.length" class="empty-state">
        <p class="empty-title">Start a conversation</p>
        <p class="empty-subtitle">
          Ask questions, brainstorm ideas, or draft content. Replies stream in
          real time.
        </p>
        <div class="suggestions">
          <button
            v-for="prompt in suggestions"
            :key="prompt"
            type="button"
            class="suggestion-btn"
            :disabled="chatStore.loading"
            @click="sendSuggestion(prompt)"
          >
            {{ prompt }}
          </button>
        </div>
      </div>

      <div
        v-for="msg in chatStore.messages"
        :key="msg.id"
        :class="['message', msg.role]"
      >
        <div class="message-content">
          <template v-if="msg.role === 'assistant' && msg.streaming && !msg.content">
            <span class="typing-indicator" aria-label="Assistant is typing">
              <span></span><span></span><span></span>
            </span>
          </template>
          <template v-else>
            {{ msg.content }}<span v-if="msg.streaming" class="cursor">▋</span>
          </template>
          <span
            v-if="msg.role === 'assistant' && msg.tokensUsed"
            class="token-badge"
          >
            {{ msg.tokensUsed }} tokens
          </span>
        </div>
      </div>
    </div>

    <form class="chat-input-area" @submit.prevent="handleSend">
      <div class="input-wrap">
        <textarea
          v-model="userMessage"
          placeholder="Ask anything..."
          rows="2"
          :maxlength="MAX_MESSAGE_LENGTH"
          :disabled="chatStore.loading"
          @keydown.enter.exact.prevent="handleSend"
        />
        <p
          class="char-count"
          :class="{ warn: userMessage.length >= MAX_MESSAGE_LENGTH * 0.9 }"
        >
          {{ userMessage.length }} / {{ MAX_MESSAGE_LENGTH }}
        </p>
      </div>
      <button
        type="submit"
        :disabled="chatStore.loading || !userMessage.trim() || userMessage.length > MAX_MESSAGE_LENGTH"
      >
        {{ chatStore.streaming ? 'Streaming...' : chatStore.loading ? 'Sending...' : 'Send' }}
      </button>
    </form>
  </div>
</template>

<script setup>
import { ref, watch, nextTick, onMounted } from 'vue'
import { useChatStore } from '../stores/chatStore'
import { MAX_MESSAGE_LENGTH } from '../utils/validation'

const chatStore = useChatStore()

const suggestions = [
  'Summarize my day in 3 bullet points',
  'Help me draft a professional email',
  'Explain RAG in simple terms',
]

onMounted(() => {
  chatStore.loadConfig()
})

const userMessage = ref('')
const messagesEl = ref(null)
const shouldAutoScroll = ref(true)

const isNearBottom = (el, threshold = 80) => {
  return el.scrollHeight - el.scrollTop - el.clientHeight < threshold
}

const onMessagesScroll = () => {
  if (!messagesEl.value) return
  shouldAutoScroll.value = isNearBottom(messagesEl.value)
}

const scrollToBottom = async (force = false) => {
  await nextTick()
  const el = messagesEl.value
  if (!el) return
  if (force || shouldAutoScroll.value) {
    el.scrollTop = el.scrollHeight
    shouldAutoScroll.value = true
  }
}

watch(
  () => chatStore.messages.length,
  () => scrollToBottom(true),
)

watch(
  () =>
    chatStore.messages
      .map((m) => `${m.content}${m.streaming}`)
      .join('|'),
  () => scrollToBottom(),
)

const handleSend = async () => {
  if (!userMessage.value.trim() || chatStore.loading) return
  const text = userMessage.value
  userMessage.value = ''
  await chatStore.sendMessage(text)
}

const sendSuggestion = async (prompt) => {
  if (chatStore.loading) return
  await chatStore.sendMessage(prompt)
}

const handleClear = () => {
  if (chatStore.loading) return
  chatStore.clearMessages()
  shouldAutoScroll.value = true
}
</script>

<style scoped>
.chat-interface {
  display: flex;
  flex-direction: column;
  height: 100vh;
  height: 100dvh;
  max-width: 800px;
  margin: 0 auto;
  border: 1px solid var(--border);
  background: var(--bg);
}

.chat-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border);
}

.header-main {
  min-width: 0;
}

.chat-header h2 {
  margin: 0;
  color: var(--text-h);
  font-size: 1.25rem;
}

.model-hint {
  margin: 6px 0 0;
  font-size: 0.85rem;
  color: var(--text);
}

.model-hint .warn {
  color: #b45309;
}

.session-hint {
  margin: 4px 0 0;
  font-size: 0.85rem;
  color: var(--text);
}

.clear-btn {
  flex-shrink: 0;
  padding: 8px 14px;
  background: transparent;
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: 6px;
  font-size: 0.85rem;
  font-weight: 500;
  cursor: pointer;
}

.clear-btn:hover:not(:disabled) {
  border-color: var(--accent-border);
  color: var(--text-h);
}

.clear-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.error-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin: 0 16px;
  padding: 10px 12px;
  border-radius: 6px;
  background: #fee2e2;
  color: #991b1b;
  font-size: 0.9rem;
}

.error-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.retry-btn {
  padding: 4px 10px;
  background: #991b1b;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 0.8rem;
  font-weight: 500;
  cursor: pointer;
}

.retry-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.error-dismiss {
  flex-shrink: 0;
  padding: 0 6px;
  background: transparent;
  color: inherit;
  border: none;
  font-size: 1.25rem;
  line-height: 1;
  cursor: pointer;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  overscroll-behavior: contain;
}

.empty-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 24px 12px;
  gap: 12px;
}

.empty-title {
  margin: 0;
  font-size: 1.1rem;
  font-weight: 500;
  color: var(--text-h);
}

.empty-subtitle {
  margin: 0;
  max-width: 360px;
  font-size: 0.95rem;
  color: var(--text);
  line-height: 1.5;
}

.suggestions {
  display: flex;
  flex-direction: column;
  gap: 8px;
  width: 100%;
  max-width: 420px;
  margin-top: 8px;
}

.suggestion-btn {
  padding: 12px 16px;
  background: var(--accent-bg);
  color: var(--text-h);
  border: 1px solid var(--accent-border);
  border-radius: 8px;
  font-size: 0.9rem;
  text-align: left;
  cursor: pointer;
}

.suggestion-btn:hover:not(:disabled) {
  border-color: var(--accent);
}

.suggestion-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.message {
  display: flex;
}

.message.user {
  justify-content: flex-end;
}

.message.assistant {
  justify-content: flex-start;
}

.message-content {
  max-width: 75%;
  padding: 12px 16px;
  border-radius: 8px;
  word-wrap: break-word;
  white-space: pre-wrap;
}

.message.user .message-content {
  background: var(--accent);
  color: white;
}

.message.assistant .message-content {
  background: var(--accent-bg);
  color: var(--text-h);
  border: 1px solid var(--accent-border);
}

.typing-indicator {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  height: 1.2em;
}

.typing-indicator span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--accent);
  animation: bounce 1.2s ease-in-out infinite;
}

.typing-indicator span:nth-child(2) {
  animation-delay: 0.15s;
}

.typing-indicator span:nth-child(3) {
  animation-delay: 0.3s;
}

@keyframes bounce {
  0%,
  60%,
  100% {
    transform: translateY(0);
    opacity: 0.4;
  }
  30% {
    transform: translateY(-4px);
    opacity: 1;
  }
}

.token-badge {
  display: block;
  margin-top: 8px;
  font-size: 0.75rem;
  opacity: 0.65;
}

.cursor {
  display: inline-block;
  margin-left: 2px;
  animation: blink 1s step-end infinite;
  opacity: 0.8;
}

@keyframes blink {
  50% {
    opacity: 0;
  }
}

.chat-input-area {
  padding: 16px 20px;
  padding-bottom: max(16px, env(safe-area-inset-bottom));
  border-top: 1px solid var(--border);
  display: flex;
  gap: 10px;
  background: var(--bg);
}

.input-wrap {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.char-count {
  margin: 0;
  font-size: 0.75rem;
  color: var(--text);
  text-align: right;
  opacity: 0.7;
}

.char-count.warn {
  color: #b45309;
  opacity: 1;
}

textarea {
  width: 100%;
  min-width: 0;
  padding: 12px;
  border: 1px solid var(--border);
  border-radius: 6px;
  font-family: var(--sans);
  font-size: 16px;
  resize: none;
  background: var(--bg);
  color: var(--text-h);
}

textarea:disabled {
  opacity: 0.7;
}

button[type='submit'] {
  padding: 12px 24px;
  background: var(--accent);
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
  white-space: nowrap;
}

button[type='submit']:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

@media (max-width: 640px) {
  .chat-interface {
    max-width: none;
    border-left: none;
    border-right: none;
  }

  .chat-header {
    padding: 12px 16px;
  }

  .chat-header h2 {
    font-size: 1.1rem;
  }

  .chat-messages {
    padding: 16px;
  }

  .message-content {
    max-width: 88%;
  }

  .chat-input-area {
    flex-direction: column;
    padding: 12px 16px;
    padding-bottom: max(12px, env(safe-area-inset-bottom));
  }

  button[type='submit'] {
    width: 100%;
    padding: 14px;
  }

  .error-banner {
    margin: 0 12px;
  }
}
</style>
