export const MAX_MESSAGE_LENGTH = 10000

export function validateMessage(text) {
  const trimmed = text.trim()

  if (!trimmed) {
    return { ok: false, text: '', error: 'Message cannot be empty.' }
  }

  if (trimmed.length > MAX_MESSAGE_LENGTH) {
    return {
      ok: false,
      text: trimmed,
      error: `Message is too long (${trimmed.length}/${MAX_MESSAGE_LENGTH} characters).`,
    }
  }

  return { ok: true, text: trimmed, error: null }
}
