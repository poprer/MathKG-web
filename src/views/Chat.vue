<template>
  <div class="chat-shell">
    <!-- ✅ 消息滚动区：只滚动这里 -->
    <div class="chat-messages">
      <div v-if="messageList.length === 0" class="welcome-section">
        <div class="welcome-icon">💡</div>
        <h2>知识图谱问答助手</h2>
        <p>在下方输入您的问题，我会为您查询相关知识点并给出答案</p>
      </div>

      <div
        v-for="(message, index) in messageList"
        :key="index"
        :class="['message-item', message.type]"
      >
        <!-- ================= 用户消息 ================= -->
        <div v-if="message.type === 'user'" class="message-bubble user-bubble">
          <div class="role-label" align="right">{{ nickname }}</div>
          <div class="msg-content">
            {{ message.content }}
          </div>
        </div>

        <!-- ================= AI 消息 ================= -->
        <div v-else class="message-bubble ai-bubble">
          <div class="role-label">考研数学小助手</div>

          <div class="ai-content">
            <div v-if="message.isLoading" class="thinking-state">
              <span class="thinking-dot"></span>
              <span class="thinking-dot"></span>
              <span class="thinking-dot"></span>
              <span>正在思考...</span>
            </div>

            <!-- ✅ 渲染 markdown + katex -->
            <div
              v-else
              class="ai-text markdown-body"
              v-html="renderMarkdown(message.content)"
            ></div>
          </div>

          <div v-if="message.source && message.source.length > 0" class="source-section">
            <div class="source-title">📚 参考来源：</div>
            <div class="source-list">
              <span v-for="(src, idx) in message.source" :key="idx" class="source-tag">
                {{ typeof src === 'object' ? src.title : src }}
              </span>
            </div>
          </div>

          <div v-if="message.error" class="error-message">
            ⚠️ {{ message.error }}
          </div>
        </div>
      </div>

      <div ref="scrollAnchor"></div>
    </div>

    <!-- ✅ 固定底部输入区（像 ChatGPT） -->
    <div class="chat-input-area sticky-input">
      <div class="input-wrapper">
        <textarea
          v-model="inputQuestion"
          @keydown.enter.ctrl="sendMessage"
          @keydown.enter.exact="handleEnter"
          placeholder="请输入您的问题...（Ctrl+Enter 发送）"
          class="input-field"
          rows="3"
        ></textarea>

        <button
          @click="clearChat"
          :disabled="isLoading || messageList.length === 0"
          class="clear-btn"
        >
          🧹 清除
        </button>

        <button
          @click="sendMessage"
          :disabled="isLoading || !inputQuestion.trim()"
          class="send-btn"
        >
          <span v-if="!isLoading">📤 发送</span>
          <span v-else class="spinner-mini"></span>
        </button>
      </div>

      <p class="hint-text">💡 提示：Ctrl+Enter 快速发送，或点击发送按钮</p>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted, watch } from 'vue'

// ✅ Markdown + KaTeX
import MarkdownIt from 'markdown-it'
import mk from 'markdown-it-katex'
import 'katex/dist/katex.min.css'

// ⚠️ 按你原来写的保留：如果你的前端有代理到 /api，就用 8080；
// 如果你是直接请求 FastAPI(8000)，这里改成 http://localhost:8000/api
const API_BASE_URL = 'http://localhost:8080/api'

// ✅ 初始化 markdown-it
const md = new MarkdownIt({
  html: true,
  breaks: true,
  linkify: true
}).use(mk)

function renderMarkdown(text) {
  if (!text) return ''
  return md.render(text)
}

const messageList = ref([])
const inputQuestion = ref('')
const isLoading = ref(false)
const scrollAnchor = ref(null)

const currentUserId = ref(1)
const storageKey = ref('chat_history_user_1')

// ✅ 昵称：从 localStorage 读取（Profile.vue 已写入）
const nickname = ref(localStorage.getItem('nickname') || '我')

function syncNickname() {
  nickname.value = localStorage.getItem('nickname') || '我'
}

onMounted(() => {
  // 读取用户ID
  const userStr = localStorage.getItem('user') || localStorage.getItem('userInfo')
  if (userStr) {
    try {
      const userObj = JSON.parse(userStr)
      currentUserId.value = userObj.id || userObj.userId || 1
    } catch (e) {
      console.error('解析用户信息失败', e)
    }
  }

  // 每个用户单独存一份聊天记录
  storageKey.value = `chat_history_user_${currentUserId.value}`

  // 读取历史记录
  const cached = localStorage.getItem(storageKey.value)
  if (cached) {
    try {
      messageList.value = JSON.parse(cached) || []
    } catch (e) {
      console.error('聊天记录解析失败', e)
    }
  }

  // 同步昵称 + 监听 storage 变化（跨页面同步）
  syncNickname()
  window.addEventListener('storage', (e) => {
    if (e.key === 'nickname') syncNickname()
  })

  nextTick(() => scrollToBottom())
})

// 自动保存聊天记录
watch(
  messageList,
  (val) => {
    const cleaned = (val || []).map((m) => ({
      ...m,
      isLoading: false
    }))
    localStorage.setItem(storageKey.value, JSON.stringify(cleaned))
  },
  { deep: true }
)

async function scrollToBottom() {
  await nextTick()
  scrollAnchor.value?.scrollIntoView({ behavior: 'smooth' })
}

async function sendMessage() {
  const question = inputQuestion.value.trim()
  if (!question) return
  if (isLoading.value) return

  try {
    isLoading.value = true

    messageList.value.push({
      type: 'user',
      content: question,
      source: null,
      error: null,
      isLoading: false
    })

    inputQuestion.value = ''
    await scrollToBottom()

    const aiMessageIndex = messageList.value.length
    messageList.value.push({
      type: 'ai',
      content: '',
      source: null,
      error: null,
      isLoading: true
    })
    await scrollToBottom()

    const response = await fetchAnswer(question)

    if (response.error) {
      messageList.value[aiMessageIndex] = {
        type: 'ai',
        content: '',
        source: null,
        error: response.error,
        isLoading: false
      }
    } else {
      messageList.value[aiMessageIndex] = {
        type: 'ai',
        content: response.answer || '没有获取到回答',
        source: response.source && response.source.length > 0 ? response.source : null,
        error: null,
        isLoading: false
      }
    }

    await scrollToBottom()
  } catch (error) {
    console.error('发送消息失败:', error)
    messageList.value.push({
      type: 'ai',
      content: '',
      source: null,
      error: '发送失败，请检查网络连接',
      isLoading: false
    })
    await scrollToBottom()
  } finally {
    isLoading.value = false
  }
}

function handleEnter(event) {
  event.preventDefault()
  sendMessage()
}

async function fetchAnswer(question) {
  try {
    const response = await fetch(`${API_BASE_URL}/chat/send`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        userId: currentUserId.value,
        question: question
      })
    })

    if (!response.ok) throw new Error(`HTTP ${response.status}`)
    const data = await response.json()

    return {
      answer: data.answer || '',
      source: data.sources || [],
      error: null
    }
  } catch (error) {
    console.error('API调用失败:', error)
    return {
      answer: '',
      source: [],
      error: `API调用失败: ${error.message}`
    }
  }
}

function clearChat() {
  if (confirm('确定要清除所有聊天记录吗？')) {
    messageList.value = []
    inputQuestion.value = ''
    localStorage.removeItem(storageKey.value)
    scrollToBottom()
  }
}
</script>

<style scoped>
/* ✅ 外层：占满父容器 */
.chat-shell{
  height: 100vh;     /* 关键：直接占满视口 */
  min-height: 0;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  overflow: hidden;
}


/* ✅ 只让消息区滚动 */
.chat-messages {
  flex: 1;
  min-height: 0;
  overflow-y: auto;

  padding: 24px 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;

  /* ✅ 给底部输入区留空间，避免被遮挡 */
  padding-bottom: 180px;
}

/* ✅ 输入区固定在底部（sticky） */
.sticky-input{
  position: fixed;
  left: 240px;             /* 你的左侧菜单宽度是 240px */
  right: 0;
  bottom: 0;
  z-index: 999;

  background: #fff;
  box-shadow: 0 -6px 16px rgba(0, 0, 0, 0.06);
}


/* —— 你原样式保持 —— */
.welcome-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  text-align: center;
}
.welcome-icon {
  font-size: 48px;
  margin-bottom: 16px;
}
.welcome-section h2 {
  font-size: 28px;
  color: #333;
  margin: 0 0 12px 0;
  font-weight: 600;
}
.welcome-section p {
  font-size: 16px;
  color: #666;
  margin: 0;
}
.message-item {
  display: flex;
  animation: messageSlideIn 0.3s ease;
}
@keyframes messageSlideIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
.message-item.user { justify-content: flex-end; }
.message-item.ai { justify-content: flex-start; }
.message-bubble {
  max-width: 70%;
  word-wrap: break-word;
  word-break: break-word;
  border-radius: 12px;
  padding: 12px 16px;
  line-height: 1.6;
  font-size: 14px;
}
.user-bubble {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-bottom-right-radius: 4px;
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
}
.ai-bubble {
  background: white;
  color: #333;
  border-bottom-left-radius: 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}
.role-label {
  font-size: 12px;
  opacity: 0.85;
  margin-bottom: 6px;
  font-weight: 600;
}
.user-bubble .role-label { color: rgba(255, 255, 255, 0.9); }
.ai-bubble .role-label { color: #888; }
.msg-content { white-space: pre-wrap; word-break: break-word; }

.ai-content { margin-bottom: 8px; }
.thinking-state {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #999;
  font-size: 13px;
}
.thinking-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #667eea;
  animation: thinkingDot 1.4s infinite;
}
.thinking-dot:nth-child(2) { animation-delay: 0.2s; }
.thinking-dot:nth-child(3) { animation-delay: 0.4s; }
@keyframes thinkingDot {
  0%, 60%, 100% { opacity: 0.3; transform: translateY(0); }
  30% { opacity: 1; transform: translateY(-6px); }
}

.ai-text { white-space: pre-wrap; word-break: break-word; }

/* ✅ Markdown + KaTeX 显示 */
.markdown-body { line-height: 1.8; font-size: 14px; }
.markdown-body p { margin: 8px 0; }
.markdown-body :deep(.katex) { font-size: 1em; }
.markdown-body :deep(.katex-display) { margin: 12px 0; overflow-x: auto; }

.source-section {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #f0f0f0;
}
.source-title {
  font-size: 12px;
  font-weight: 600;
  color: #667eea;
  margin-bottom: 8px;
}
.source-list { display: flex; flex-wrap: wrap; gap: 6px; }
.source-tag {
  display: inline-block;
  background: #f0f4ff;
  color: #667eea;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 12px;
  border: 1px solid #d0d9ff;
}
.error-message {
  margin-top: 8px;
  padding: 8px 12px;
  background: #ffebee;
  color: #c62828;
  border-radius: 6px;
  font-size: 13px;
  border-left: 3px solid #c62828;
}

.chat-input-area {
  padding: 20px;
  border-top: 1px solid #ddd;
}

.input-wrapper { display: flex; gap: 12px; margin-bottom: 8px; }
.input-field {
  flex: 1;
  padding: 12px 16px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 14px;
  font-family: inherit;
  resize: none;
  outline: none;
  transition: all 0.3s ease;
  max-height: 120px;
}
.input-field:focus {
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}
.input-field::placeholder { color: #999; }

.send-btn {
  padding: 12px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  font-size: 14px;
  transition: all 0.3s ease;
  min-width: 100px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
}
.send-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}
.send-btn:disabled { opacity: 0.6; cursor: not-allowed; }

.clear-btn {
  padding: 12px 16px;
  background: #fff;
  color: #666;
  border: 1px solid #ddd;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  font-size: 14px;
  transition: all 0.3s ease;
  min-width: 80px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
}
.clear-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}
.clear-btn:disabled { opacity: 0.6; cursor: not-allowed; }

.spinner-mini {
  width: 14px;
  height: 14px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top: 2px solid white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}
@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }

.hint-text { font-size: 12px; color: #999; margin: 0; text-align: center; }

@media (max-width: 768px) {
  .message-bubble { max-width: 85%; }
  .chat-messages{
  flex: 1;
  min-height: 0;
  overflow-y: auto;

  padding: 24px 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;

  padding-bottom: 220px;   /* 关键：留出 fixed 输入框高度 */
}

  .chat-input-area { padding: 16px; }
  .input-wrapper { gap: 8px; }
  .send-btn { min-width: 80px; padding: 10px 16px; font-size: 13px; }
  .input-field { padding: 10px 12px; font-size: 13px; }
  .welcome-section h2 { font-size: 22px; }
  .welcome-icon { font-size: 36px; }
  .clear-btn { min-width: 70px; padding: 10px 12px; font-size: 13px; }
}

.chat-messages::-webkit-scrollbar { width: 6px; }
.chat-messages::-webkit-scrollbar-track { background: transparent; }
.chat-messages::-webkit-scrollbar-thumb { background: #ddd; border-radius: 3px; }
.chat-messages::-webkit-scrollbar-thumb:hover { background: #bbb; }

</style>
