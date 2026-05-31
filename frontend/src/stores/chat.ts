/**
 * 聊天状态管理 —— Pinia Store
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { AgentChatResponse } from '@/types'
import { post } from '@/api'

export const useChatStore = defineStore('chat', () => {
  const sessionId = ref<string>('')
  const messages = ref<Array<{ role: string; content: string; agent?: string; skills?: string[] }>>([])
  const isLoading = ref(false)

  async function sendMessage(message: string) {
    isLoading.value = true
    // 添加用户消息
    messages.value.push({ role: 'user', content: message })

    try {
      const res = await post<AgentChatResponse>('/agent/chat', {
        message,
        session_id: sessionId.value || undefined,
      })

      const data = res.data
      sessionId.value = data.session_id

      // 添加AI响应
      messages.value.push({
        role: 'assistant',
        content: data.response.content,
        agent: data.agent,
        skills: data.skills_used,
      })
    } catch (error) {
      messages.value.push({
        role: 'system',
        content: '抱歉，服务暂时不可用，请稍后再试。',
      })
    } finally {
      isLoading.value = false
    }
  }

  function clearMessages() {
    messages.value = []
    sessionId.value = ''
  }

  return { sessionId, messages, isLoading, sendMessage, clearMessages }
})
