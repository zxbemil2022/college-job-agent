<template>
  <div class="chat-container">
    <!-- 顶部标题栏 -->
    <div class="chat-header">
      <h3>🤖 AI求职助手</h3>
      <div class="header-actions">
        <el-tag size="small" type="info" v-if="chatStore.sessionId">
          会话: {{ chatStore.sessionId.slice(0, 8) }}...
        </el-tag>
        <el-button size="small" @click="chatStore.clearMessages()">清空对话</el-button>
      </div>
    </div>

    <!-- 快捷意图入口 -->
    <div class="quick-intents" v-if="chatStore.messages.length === 0">
      <el-card header="💡 快速开始">
        <div class="intent-grid">
          <el-button v-for="intent in quickIntents" :key="intent.label"
            :type="intent.type" @click="quickSend(intent.message)">
            {{ intent.icon }} {{ intent.label }}
          </el-button>
        </div>
      </el-card>
    </div>

    <!-- 消息列表 -->
    <div class="chat-messages" ref="messagesRef">
      <div v-for="(msg, idx) in chatStore.messages" :key="idx"
        :class="['message', msg.role === 'user' ? 'message-user' : 'message-ai']">
        <div class="message-avatar">
          {{ msg.role === 'user' ? '👤' : '🤖' }}
        </div>
        <div class="message-body">
          <div class="message-meta" v-if="msg.agent">
            <el-tag size="small" type="success">{{ msg.agent }}</el-tag>
            <el-tag size="small" type="warning" v-for="s in msg.skills" :key="s" style="margin-left: 4px">
              {{ s }}
            </el-tag>
          </div>
          <div class="message-content" v-html="renderMarkdown(msg.content)"></div>
        </div>
      </div>
      <!-- 加载中 -->
      <div v-if="chatStore.isLoading" class="message message-ai">
        <div class="message-avatar">🤖</div>
        <div class="message-body">
          <el-icon class="is-loading"><Loading /></el-icon> 思考中...
        </div>
      </div>
    </div>

    <!-- 输入区 -->
    <div class="chat-input">
      <el-input v-model="inputText" type="textarea" :rows="3" placeholder="输入消息，如：帮我优化简历 / 模拟面试 / 搜索Java实习岗位..."
        @keyup.enter.ctrl="handleSend" resize="none" />
      <el-button type="primary" :loading="chatStore.isLoading" @click="handleSend"
        style="margin-top: 8px; width: 100%;">
        发送 (Ctrl+Enter)
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, watch } from 'vue'
import { useChatStore } from '@/stores/chat'
import MarkdownIt from 'markdown-it'

const chatStore = useChatStore()
const inputText = ref('')
const messagesRef = ref<HTMLElement>()

const md = new MarkdownIt({ breaks: true })

const quickIntents = [
  { icon: '✏️', label: '优化简历', message: '帮我优化简历', type: 'primary' as const },
  { icon: '🎯', label: '模拟面试', message: '开始一场技术面试模拟', type: 'success' as const },
  { icon: '🔍', label: '搜索岗位', message: '帮我搜索Java实习岗位', type: 'warning' as const },
  { icon: '⚖️', label: 'Offer对比', message: '帮我对比两个Offer', type: 'danger' as const },
  { icon: '🗺️', label: '求职规划', message: '帮我做求职规划', type: 'info' as const },
]

function renderMarkdown(text: string) {
  return md.render(text)
}

async function handleSend() {
  const text = inputText.value.trim()
  if (!text) return
  inputText.value = ''
  await chatStore.sendMessage(text)
  await scrollToBottom()
}

function quickSend(message: string) {
  inputText.value = message
  handleSend()
}

async function scrollToBottom() {
  await nextTick()
  if (messagesRef.value) {
    messagesRef.value.scrollTop = messagesRef.value.scrollHeight
  }
}

watch(() => chatStore.messages.length, scrollToBottom)
</script>

<style scoped>
.chat-container {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 40px);
  max-width: 900px;
  margin: 0 auto;
}
.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #eee;
}
.chat-header h3 {
  margin: 0;
}
.header-actions {
  display: flex;
  gap: 8px;
  align-items: center;
}
.quick-intents {
  margin: 12px 0;
}
.intent-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px 0;
}
.message {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}
.message-user {
  flex-direction: row-reverse;
}
.message-user .message-body {
  background: #e6f4ff;
  border-radius: 12px 0 12px 12px;
}
.message-ai .message-body {
  background: #fff;
  border-radius: 0 12px 12px 12px;
}
.message-avatar {
  font-size: 28px;
  flex-shrink: 0;
}
.message-body {
  padding: 12px 16px;
  max-width: 75%;
  box-shadow: 0 1px 4px rgba(0,0,0,0.05);
}
.message-meta {
  margin-bottom: 8px;
}
.message-content {
  line-height: 1.7;
  word-break: break-word;
}
.message-content :deep(p) {
  margin: 4px 0;
}
.chat-input {
  padding: 12px 0;
  border-top: 1px solid #eee;
}
</style>
