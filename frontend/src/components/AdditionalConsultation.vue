<template>
  <div class="consultation-modal" v-if="isOpen" @click="closeModal">
    <div 
      class="consultation-content" 
      :class="{ 'dragging': isDragging }"
      :style="modalPosition.x || modalPosition.y ? { transform: `translate(${modalPosition.x}px, ${modalPosition.y}px)` } : {}"
      @click.stop
    >
      <div class="consultation-header" @mousedown="startDrag">
        <h3>🤖 AI 추가 상담</h3>
        <button @click="closeModal" class="close-btn">&times;</button>
      </div>
      
      <div class="consultation-body">
        <!-- 문진 요약 표시 -->
        <div class="diagnosis-summary" v-if="diagnosisSummary">
          <h4>📋 문진 결과 요약</h4>
          <div class="summary-content">
            <p><strong>나이/성별:</strong> {{ diagnosisSummary.age }}세 {{ diagnosisSummary.gender }}</p>
            <p><strong>주요 증상:</strong> {{ diagnosisSummary.mainSymptom }}</p>
            <p><strong>증상 부위:</strong> {{ diagnosisSummary.bodyArea }} > {{ diagnosisSummary.bodyPart }}</p>
            <div class="ai-result">
              <strong>AI 진단 결과:</strong>
              <div class="ai-result-content">{{ diagnosisSummary.aiReply.substring(0, 200) }}...</div>
            </div>
          </div>
        </div>

        <!-- 채팅 영역 -->
        <div class="chat-container">
          <div class="chat-messages" ref="chatMessages">
            <div v-for="(message, index) in messages" :key="index" 
                 :class="['message', message.type]">
              <div class="message-content">
                <div v-if="message.type === 'user'" class="user-avatar">👤</div>
                <div v-else class="ai-avatar">🤖</div>
                <div class="message-text" v-html="formatMessage(message.text)"></div>
              </div>
            </div>
            <div v-if="isLoading" class="message ai">
              <div class="message-content">
                <div class="ai-avatar">🤖</div>
                <div class="message-text">
                  <div class="typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 입력 영역 -->
        <div class="chat-input">
          <textarea 
            v-model="currentMessage" 
            @keydown.enter.prevent="sendMessage"
            placeholder="추가로 궁금한 점을 질문해보세요..."
            :disabled="isLoading"
            rows="2"
          ></textarea>
          <button @click="sendMessage" :disabled="!currentMessage.trim() || isLoading" class="send-btn">
            전송
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'
import axios from 'axios'

const props = defineProps({
  isOpen: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['close'])

const messages = ref([])
const currentMessage = ref('')
const isLoading = ref(false)
const chatMessages = ref(null)
const diagnosisSummary = ref(null)

// 드래그 관련 상태
const isDragging = ref(false)
const dragOffset = ref({ x: 0, y: 0 })
const modalPosition = ref({ x: 0, y: 0 })

const closeModal = () => {
  emit('close')
  // 모달 닫을 때 위치 리셋
  modalPosition.value = { x: 0, y: 0 }
}

const startDrag = (e) => {
  // 닫기 버튼 클릭 시 드래그 시작하지 않음
  if (e.target.closest('.close-btn')) {
    return
  }
  
  isDragging.value = true
  const contentElement = e.currentTarget.closest('.consultation-content')
  if (!contentElement) return
  
  const rect = contentElement.getBoundingClientRect()
  // 현재 모달 위치에서 마우스까지의 오프셋 계산
  dragOffset.value = {
    x: e.clientX - rect.left,
    y: e.clientY - rect.top
  }
  
  const handleMouseMove = (moveEvent) => {
    if (!isDragging.value) return
    
    const modal = document.querySelector('.consultation-modal')
    if (!modal) return
    
    const modalRect = modal.getBoundingClientRect()
    // 모달 컨테이너 내부에서의 새 위치 계산
    const newX = moveEvent.clientX - modalRect.left - dragOffset.value.x
    const newY = moveEvent.clientY - modalRect.top - dragOffset.value.y
    
    // 화면 밖으로 나가지 않도록 제한 (모달 크기의 50% 이내)
    const maxOffset = 200 // 최대 이동 거리 제한
    modalPosition.value = {
      x: Math.max(-maxOffset, Math.min(maxOffset, newX)),
      y: Math.max(-maxOffset, Math.min(maxOffset, newY))
    }
    
    moveEvent.preventDefault()
  }
  
  const handleMouseUp = () => {
    isDragging.value = false
    document.removeEventListener('mousemove', handleMouseMove)
    document.removeEventListener('mouseup', handleMouseUp)
  }
  
  document.addEventListener('mousemove', handleMouseMove)
  document.addEventListener('mouseup', handleMouseUp)
  
  e.preventDefault() // 텍스트 선택 방지
}

const formatMessage = (text) => {
  return text.replace(/\n/g, '<br>').replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
}

const sendMessage = async () => {
  if (!currentMessage.value.trim() || isLoading.value) return

  const userMessage = currentMessage.value.trim()
  currentMessage.value = ''
  
  // 사용자 메시지 추가
  messages.value.push({
    type: 'user',
    text: userMessage,
    timestamp: new Date()
  })

  isLoading.value = true
  scrollToBottom()

  try {
    // 문진 데이터 가져오기
    const aiReply = sessionStorage.getItem('aiReply') || ''
    const userInfo = {
      age: sessionStorage.getItem('userAge') || '',
      gender: sessionStorage.getItem('userGender') || '',
      mainSymptom: sessionStorage.getItem('mainSymptom') || '',
      bodyArea: sessionStorage.getItem('bodyArea') || '',
      bodyPart: sessionStorage.getItem('bodyPart') || ''
    }

    // ChatGPT API 호출
    const response = await axios.post('/additional-consultation', {
      message: userMessage,
      aiReply: aiReply,
      userInfo: userInfo
    })

    if (response.data.success) {
      messages.value.push({
        type: 'ai',
        text: response.data.reply,
        timestamp: new Date()
      })
      
      // 대체 응답인 경우 추가 안내
      if (response.data.fallback) {
        messages.value.push({
          type: 'ai',
          text: '💡 참고: 위 정보는 일반적인 의료 정보입니다. 정확한 진단과 치료는 반드시 의료 전문가와 상담하세요.',
          timestamp: new Date()
        })
      }
    } else {
      messages.value.push({
        type: 'ai',
        text: '죄송합니다. 상담 처리 중 오류가 발생했습니다. 다시 시도해주세요.',
        timestamp: new Date()
      })
    }
  } catch (error) {
    console.error('상담 요청 오류:', error)
    console.error('상담 요청 오류 상세:', error.response?.data || error.message)
    
    let errorMessage = '죄송합니다. 서버 연결에 문제가 있습니다. 잠시 후 다시 시도해주세요.'
    
    if (error.response && error.response.data) {
      const errorData = error.response.data
      // success가 false인 경우에도 reply가 있을 수 있음
      if (errorData.reply) {
        messages.value.push({
          type: 'ai',
          text: errorData.reply,
          timestamp: new Date()
        })
        isLoading.value = false
        scrollToBottom()
        return
      }
      if (errorData.error) {
        errorMessage = errorData.error
      } else if (errorData.message) {
        errorMessage = errorData.message
      }
    } else if (error.code === 'NETWORK_ERROR' || error.message?.includes('Network Error')) {
      errorMessage = '네트워크 연결을 확인해주세요.'
    } else if (error.code === 'TIMEOUT' || error.message?.includes('timeout')) {
      errorMessage = '요청 시간이 초과되었습니다. 다시 시도해주세요.'
    } else if (error.message) {
      errorMessage = error.message
    }
    
    messages.value.push({
      type: 'ai',
      text: `❌ ${errorMessage}`,
      timestamp: new Date()
    })
  } finally {
    isLoading.value = false
    scrollToBottom()
  }
}

const scrollToBottom = () => {
  nextTick(() => {
    if (chatMessages.value) {
      chatMessages.value.scrollTop = chatMessages.value.scrollHeight
    }
  })
}

const initializeDiagnosisSummary = () => {
  const aiReply = sessionStorage.getItem('aiReply')
  if (aiReply) {
    diagnosisSummary.value = {
      age: sessionStorage.getItem('userAge') || '미입력',
      gender: sessionStorage.getItem('userGender') || '미입력',
      mainSymptom: sessionStorage.getItem('mainSymptom') || '미입력',
      bodyArea: sessionStorage.getItem('bodyArea') || '미입력',
      bodyPart: sessionStorage.getItem('bodyPart') || '미입력',
      aiReply: aiReply
    }
  }
}

onMounted(() => {
  initializeDiagnosisSummary()
  
  // 초기 AI 인사 메시지
  if (messages.value.length === 0) {
    messages.value.push({
      type: 'ai',
      text: '안녕하세요! AI 의료 상담 어시스턴트입니다. 문진 결과를 바탕으로 추가 질문이나 궁금한 점이 있으시면 언제든 말씀해주세요. 정확한 진단은 반드시 의료 전문가에게 받으시기 바랍니다.',
      timestamp: new Date()
    })
  }
})
</script>

<style scoped>
.consultation-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.consultation-content {
  background: white;
  border-radius: 12px;
  width: 90%;
  max-width: 800px;
  max-height: 90vh;
  display: flex;
  flex-direction: column;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
  /* 텍스트 선택 및 복사 가능 */
  -webkit-user-select: text;
  -moz-user-select: text;
  -ms-user-select: text;
  user-select: text;
  cursor: default;
  transition: transform 0.1s ease-out;
  position: relative; /* 드래그 위치 기준 */
}

.consultation-content.dragging {
  transition: none;
}

.consultation-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #e0e0e0;
  background: #f8f9fa;
  border-radius: 12px 12px 0 0;
  cursor: move; /* 헤더는 드래그 가능하게 (모달 이동용) */
  -webkit-user-select: text;
  -moz-user-select: text;
  -ms-user-select: text;
  user-select: text;
}

.consultation-header .close-btn {
  cursor: pointer; /* 닫기 버튼은 포인터 커서 */
}

.consultation-header .close-btn {
  cursor: pointer; /* 닫기 버튼은 포인터 커서 */
}

.consultation-header h3 {
  margin: 0;
  color: #2c3e50;
  font-size: 18px;
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #666;
  padding: 0;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.close-btn:hover {
  color: #e74c3c;
}

.consultation-body {
  display: flex;
  flex-direction: column;
  min-height: 500px;
  max-height: calc(90vh - 150px);
  /* 텍스트 선택 및 복사 가능 */
  -webkit-user-select: text;
  -moz-user-select: text;
  -ms-user-select: text;
  user-select: text;
}

.diagnosis-summary {
  padding: 15px 20px;
  background: #e8f5e8;
  border-bottom: 1px solid #d0e7d0;
}

.diagnosis-summary h4 {
  margin: 0 0 10px 0;
  color: #2c3e50;
  font-size: 14px;
}

.summary-content p {
  margin: 5px 0;
  font-size: 13px;
  color: #555;
}

.ai-result {
  margin-top: 10px;
}

.ai-result-content {
  background: white;
  padding: 8px;
  border-radius: 4px;
  font-size: 12px;
  color: #666;
  margin-top: 5px;
  max-height: 60px;
  overflow-y: auto;
}

.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #fafafa;
}

.message {
  margin-bottom: 15px;
  display: flex;
}

.message.user {
  justify-content: flex-end;
}

.message.ai {
  justify-content: flex-start;
}

.message-content {
  display: flex;
  align-items: flex-start;
  max-width: 80%;
}

.user .message-content {
  flex-direction: row-reverse;
}

.user-avatar, .ai-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  margin: 0 8px;
  flex-shrink: 0;
}

.user-avatar {
  background: #3498db;
  color: white;
}

.ai-avatar {
  background: #2ecc71;
  color: white;
}

.message-text {
  background: white;
  padding: 12px 16px;
  border-radius: 18px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  line-height: 1.6;
  font-size: 14px;
  word-wrap: break-word;
  white-space: pre-wrap;
}

.user .message-text {
  background: #3498db;
  color: white;
}

.typing-indicator {
  display: flex;
  align-items: center;
  gap: 4px;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #999;
  animation: typing 1.4s infinite ease-in-out;
}

.typing-indicator span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-indicator span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%, 60%, 100% {
    transform: translateY(0);
    opacity: 0.5;
  }
  30% {
    transform: translateY(-10px);
    opacity: 1;
  }
}

.chat-input {
  padding: 20px;
  border-top: 1px solid #e0e0e0;
  background: white;
  display: flex;
  gap: 10px;
  align-items: flex-end;
}

.chat-input textarea {
  flex: 1;
  border: 1px solid #ddd;
  border-radius: 20px;
  padding: 12px 16px;
  resize: none;
  font-family: inherit;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
}

.chat-input textarea:focus {
  border-color: #3498db;
}

.chat-input textarea:disabled {
  background: #f5f5f5;
  color: #999;
}

.send-btn {
  background: #3498db;
  color: white;
  border: none;
  border-radius: 20px;
  padding: 12px 20px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: background-color 0.2s;
}

.send-btn:hover:not(:disabled) {
  background: #2980b9;
}

.send-btn:disabled {
  background: #bdc3c7;
  cursor: not-allowed;
}
</style>
