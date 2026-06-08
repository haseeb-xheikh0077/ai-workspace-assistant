<template>
  <div class="chat-interface">
    <header class="chat-header">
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
    </header>

    <div v-if="chatStore.error" class="error-banner">
      {{ chatStore.error }}
    </div>

    <div class="chat-messages" ref="messagesEl">
      <div
        v-for="msg in chatStore.messages"
        :key="msg.id"
        :class="['message', msg.role]"
      >
        <div class="message-content">
          {{ msg.content }}<span v-if="msg.streaming" class="cursor">▋</span>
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
      <textarea
        v-model="userMessage"
        placeholder="Ask anything..."
        rows="2"
        :disabled="chatStore.loading"
        @keydown.enter.exact.prevent="handleSend"
      />
      <button type="submit" :disabled="chatStore.loading || !userMessage.trim()">
        {{ chatStore.streaming ? 'Streaming...' : chatStore.loading ? 'Sending...' : 'Send' }}
      </button>
    </form>
  </div>
</template>

<script setup>
import { ref, watch, nextTick, onMounted } from 'vue'
import { useChatStore } from '../stores/chatStore'

const chatStore = useChatStore()

onMounted(() => {
  chatStore.loadConfig()
})
const userMessage = ref('')
const messagesEl = ref(null)

const scrollToBottom = async () => {
  await nextTick()
  if (messagesEl.value) {
    messagesEl.value.scrollTop = messagesEl.value.scrollHeight
  }
}

watch(
  () => chatStore.messages.length,
  () => scrollToBottom(),
)

watch(
  () => chatStore.messages.map((m) => m.content).join(''),
  () => scrollToBottom(),
)

const handleSend = async () => {
  if (!userMessage.value.trim() || chatStore.loading) return
  const text = userMessage.value
  userMessage.value = ''
  await chatStore.sendMessage(text)
}
</script>

<style scoped>
.chat-interface {
  display: flex;
  flex-direction: column;
  height: 100vh;
  max-width: 800px;
  margin: 0 auto;
  border: 1px solid var(--border);
  background: var(--bg);
}

.chat-header {
  padding: 20px;
  border-bottom: 1px solid var(--border);
}

.chat-header h2 {
  margin: 0;
  color: var(--text-h);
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

.token-badge {
  display: block;
  margin-top: 8px;
  font-size: 0.75rem;
  opacity: 0.65;
}

.error-banner {
  margin: 0 20px;
  padding: 10px 12px;
  border-radius: 6px;
  background: #fee2e2;
  color: #991b1b;
  font-size: 0.9rem;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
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
  padding: 20px;
  border-top: 1px solid var(--border);
  display: flex;
  gap: 10px;
}

textarea {
  flex: 1;
  padding: 12px;
  border: 1px solid var(--border);
  border-radius: 6px;
  font-family: var(--sans);
  font-size: 16px;
  resize: none;
}

button {
  padding: 12px 24px;
  background: var(--accent);
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
}

button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
