<template>
  <div class="payment-modal" v-if="props.isOpen" @click="closeModal">
    <div 
      class="payment-content" 
      :class="{ 'dragging': isDragging }"
      :style="modalPosition.x || modalPosition.y ? { transform: `translate(${modalPosition.x}px, ${modalPosition.y}px)` } : {}"
      @click.stop
    >
      <div class="payment-header" @mousedown="startDrag">
        <h3>💳 AI 진단 결제</h3>
        <button @click="closeModal" class="close-btn">&times;</button>
      </div>
      
      <div class="payment-body">
        <!-- 결제 옵션 선택 -->
        <div class="payment-options">
          <div 
            class="payment-option" 
            :class="{ 'selected': selectedOption === 'single' }"
            @click="selectedOption = 'single'"
          >
            <div class="option-header">
              <input type="radio" :value="'single'" v-model="selectedOption" />
              <label>1회 진단</label>
              <span class="price">10,000원</span>
            </div>
            <p class="option-desc">1회 AI 진단 서비스를 이용할 수 있습니다.</p>
          </div>
          
          <div 
            class="payment-option" 
            :class="{ 'selected': selectedOption === 'monthly' }"
            @click="selectedOption = 'monthly'"
          >
            <div class="option-header">
              <input type="radio" :value="'monthly'" v-model="selectedOption" />
              <label>월간</label>
              <span class="price">30,000원</span>
            </div>
            <p class="option-desc">1개월간 무제한으로 AI 진단 서비스를 이용할 수 있습니다.</p>
          </div>
          
          <div 
            class="payment-option" 
            :class="{ 'selected': selectedOption === 'yearly' }"
            @click="selectedOption = 'yearly'"
          >
            <div class="option-header">
              <input type="radio" :value="'yearly'" v-model="selectedOption" />
              <label>년간</label>
              <span class="price">120,000원</span>
              <span class="price-note">(월 10,000원)</span>
            </div>
            <p class="option-desc">12개월간 무제한으로 AI 진단 서비스를 이용할 수 있습니다. (월 10,000원)</p>
          </div>
        </div>

        <!-- 결제 수단 선택 -->
        <div class="payment-methods">
          <h4>결제 수단 선택</h4>
          <div class="method-options">
            <label class="method-option" :class="{ 'selected': selectedMethod === 'card' }">
              <input type="radio" value="card" v-model="selectedMethod" />
              <span>💳 신용카드</span>
            </label>
            <label class="method-option" :class="{ 'selected': selectedMethod === 'auto' }">
              <input type="radio" value="auto" v-model="selectedMethod" />
              <span>🔄 자동이체</span>
            </label>
          </div>
        </div>

        <!-- PG사는 기본값(selectedPG)으로만 사용 (UI 비표시, 1등 PG만 사용) -->

        <!-- 결제 정보 요약 -->
        <div class="payment-summary">
          <div class="summary-row">
            <span>상품명:</span>
            <span>{{ 
              selectedOption === 'single' ? 'AI 진단 1회' : 
              selectedOption === 'monthly' ? 'AI 진단 월간' : 
              'AI 진단 년간' 
            }}</span>
          </div>
          <div class="summary-row">
            <span>결제 금액:</span>
            <span class="total-price">{{ 
              selectedOption === 'single' ? '10,000' : 
              selectedOption === 'monthly' ? '30,000' : 
              '120,000' 
            }}원</span>
          </div>
        </div>
      </div>

      <div class="payment-footer">
        <button @click="closeModal" class="cancel-btn">취소</button>
        <button @click="processPayment" class="pay-btn" :disabled="!selectedOption || !selectedMethod || processing">
          <span v-if="processing">결제 처리 중...</span>
          <span v-else>결제하기</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick } from 'vue'
import axios from 'axios'

const props = defineProps({
  isOpen: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['close', 'payment-success'])

// 이니시스 결제를 위한 form 요소 확인 및 준비 함수 (비동기)
const ensureInicisForm = async () => {
  // HTML에 이미 존재하는 form 확인 (index.html에 미리 생성됨)
  let inicisForm = document.getElementById('INIpayForm')
  
  if (!inicisForm) {
    // form이 없으면 동적으로 생성
    console.log('⚠️ INIpayForm이 없습니다. 동적으로 생성합니다...')
    inicisForm = document.createElement('form')
    inicisForm.id = 'INIpayForm'
    inicisForm.name = 'INIpayForm'
    inicisForm.method = 'post'
    inicisForm.action = '' // 빈 문자열 (이니시스가 내부적으로 설정)
    inicisForm.target = '_blank'
    inicisForm.style.display = 'none'
    inicisForm.style.position = 'absolute'
    inicisForm.style.top = '-9999px'
    inicisForm.style.left = '-9999px'
    
    // 필수 input 필드 추가
    const addHiddenInput = (name, value = '') => {
      const input = document.createElement('input')
      input.type = 'hidden'
      input.name = name
      input.id = name
      input.value = value
      inicisForm.appendChild(input)
    }
    
    addHiddenInput('version', '')
    addHiddenInput('mid', '')
    addHiddenInput('goodname', '')
    addHiddenInput('oid', '')
    addHiddenInput('price', '')
    addHiddenInput('currency', 'WON')
    addHiddenInput('buyername', '')
    addHiddenInput('buyertel', '')
    addHiddenInput('buyeremail', '')
    addHiddenInput('timestamp', '')
    addHiddenInput('signature', '')
    addHiddenInput('returnUrl', '')
    addHiddenInput('closeUrl', '')
    
    // body에 추가
    document.body.appendChild(inicisForm)
    await nextTick()
  }
  
  // form이 실제로 DOM에 존재하는지 확인
  const verifyForm = document.getElementById('INIpayForm')
  if (!verifyForm) {
    console.error('❌ INIpayForm을 찾을 수 없습니다')
    throw new Error('결제 폼을 찾을 수 없습니다.')
  }
  
  // form이 document.forms에 등록되어 있는지 확인
  const formInDocument = document.forms['INIpayForm'] || Array.from(document.forms).find(f => f.id === 'INIpayForm' || f.name === 'INIpayForm')
  
  // 전역 변수로도 등록 (이니시스가 찾을 수 있도록)
  if (!window.INIpayForm) {
    window.INIpayForm = verifyForm
  }
  if (!window['INIpayForm']) {
    window['INIpayForm'] = verifyForm
  }
  
  console.log('✅ INIpayForm 확인 완료:', {
    id: verifyForm.id,
    name: verifyForm.name,
    method: verifyForm.method,
    action: verifyForm.action,
    target: verifyForm.target,
    inBody: document.body.contains(verifyForm),
    inDocumentForms: !!formInDocument,
    inputCount: verifyForm.querySelectorAll('input').length,
    // 이니시스가 찾을 수 있는 모든 방법 확인
    byId: !!document.getElementById('INIpayForm'),
    byName: !!document.forms['INIpayForm'],
    byQuerySelector: !!document.querySelector('#INIpayForm'),
    byQuerySelectorName: !!document.querySelector('form[name="INIpayForm"]'),
    windowINIpayForm: !!window.INIpayForm
  })
  
  return verifyForm
}

// 모달이 열릴 때 이니시스 form 미리 생성 및 스크립트 미리 로드
watch(() => props.isOpen, async (newVal) => {
  console.log('📋 PaymentModal isOpen 변경:', newVal)
  if (newVal) {
    console.log('✅ 결제 모달이 열렸습니다!')
    // 모달이 열릴 때 form 요소 생성 및 스크립트 미리 로드 (비동기)
    try {
      await ensureInicisForm()
      // 모달이 열릴 때 스크립트를 적극적으로 미리 로드 (최대 2회 시도)
      console.log('🔄 모달 열림 - 이니시스 스크립트 미리 로드 시작...')
      let preloadAttempts = 0
      const maxPreloadAttempts = 2
      
      while (preloadAttempts < maxPreloadAttempts) {
        try {
          preloadAttempts++
          await loadInicisScript()
          console.log('✅ 모달 열릴 때 스크립트 미리 로드 성공')
          break
        } catch (error) {
          console.warn(`⚠️ 모달 열릴 때 스크립트 미리 로드 시도 ${preloadAttempts} 실패:`, error.message)
          if (preloadAttempts >= maxPreloadAttempts) {
            console.warn('⚠️ 모달 열릴 때 스크립트 미리 로드 최종 실패 (결제 시 재시도됨)')
          } else {
            // 재시도 전 짧은 대기
            await new Promise(resolve => setTimeout(resolve, 1000))
          }
        }
      }
    } catch (error) {
      console.error('❌ 모달 열릴 때 form 생성 실패:', error)
    }
  }
})

const selectedOption = ref('single') // 'single', 'monthly', or 'yearly'
const selectedMethod = ref('card') // 'card', 'auto'
// PG사 기본값: 1순위 PG만 사용 (UI 비표시)
// 필요 시 'inicis' → 'toss'로 변경하면 전체 결제 흐름이 해당 PG로 동작합니다.
const selectedPG = ref('inicis') // 'inicis', 'toss' (나이스페이 제거됨)
const processing = ref(false)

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
  const contentElement = e.currentTarget.closest('.payment-content')
  if (!contentElement) return
  
  const rect = contentElement.getBoundingClientRect()
  // 현재 모달 위치에서 마우스까지의 오프셋 계산
  dragOffset.value = {
    x: e.clientX - rect.left,
    y: e.clientY - rect.top
  }
  
  const handleMouseMove = (moveEvent) => {
    if (!isDragging.value) return
    
    const modal = document.querySelector('.payment-modal')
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

const processPayment = async () => {
  console.log('💳 결제 버튼 클릭됨!')
  console.log('📋 결제 옵션:', selectedOption.value)
  console.log('📋 결제 수단:', selectedMethod.value)
  console.log('📋 PG사:', selectedPG.value)
  
  if (!selectedOption.value || !selectedMethod.value || !selectedPG.value) {
    console.warn('⚠️ 결제 옵션 또는 결제 수단이 선택되지 않음')
    alert('결제 옵션과 결제 수단을 선택해주세요.')
    return
  }

  console.log('✅ 결제 처리 시작...')
  processing.value = true

  try {
    // 사용자 ID 가져오기
    const token = sessionStorage.getItem('token')
    let userId = null
    if (token) {
      try {
        // JWT 토큰에서 user_id 추출 (간단한 파싱)
        const payload = JSON.parse(atob(token.split('.')[1]))
        userId = payload.user_id || payload.id
      } catch (e) {
        console.warn('토큰 파싱 실패:', e)
      }
    }
    
    if (!userId) {
      alert('로그인이 필요합니다.')
      processing.value = false
      return
    }

    // 1. 결제 초기화 (주문번호 발급)
    // 재시도 로직 추가 (502, 503, 504 에러 시)
    let initResponse = null
    const MAX_RETRIES = 3
    let retryCount = 0
    let lastError = null
    
    while (retryCount < MAX_RETRIES) {
      try {
        initResponse = await axios.post('/api/payment/init', {
          user_id: userId,
          payment_type: selectedOption.value,
          payment_method: selectedMethod.value,
          amount: 10000
        }, {
          timeout: 30000 // 30초 타임아웃
        })
        break // 성공 시 루프 종료
      } catch (error) {
        lastError = error
        const status = error.response?.status
        const isRetryable = status === 502 || status === 503 || status === 504 || 
                           error.code === 'ECONNABORTED' || error.code === 'ERR_NETWORK'
        
        if (isRetryable && retryCount < MAX_RETRIES - 1) {
          retryCount++
          const delay = retryCount * 1000 // 1초, 2초, 3초 대기
          console.warn(`⚠️ 결제 초기화 실패 (${status || error.code}). ${delay/1000}초 후 재시도... (${retryCount}/${MAX_RETRIES})`)
          await new Promise(resolve => setTimeout(resolve, delay))
          continue
        } else {
          throw error // 재시도 불가능하거나 최대 횟수 초과 시 에러 throw
        }
      }
    }

    if (!initResponse || !initResponse.data.success) {
      throw new Error(initResponse?.data?.error || lastError?.response?.data?.error || '결제 초기화 실패')
    }

    const { order_id, payment_id, inicis_params } = initResponse.data

    // 2. PG사별 결제 위젯 호출
    if (selectedPG.value === 'inicis') {
      // 이니시스는 결제 창을 열고 즉시 반환되므로 processing 상태는 processInicisPayment 내부에서 처리
      await processInicisPayment(order_id, payment_id, inicis_params)
      // processInicisPayment 내부에서 결제 창이 열리면 processing.value = false로 설정됨
    } else if (selectedPG.value === 'toss') {
      await processTossPayment(order_id, payment_id)
      processing.value = false
    } else {
      throw new Error('지원하지 않는 PG사입니다.')
    }
  } catch (error) {
    console.error('결제 오류:', error)
    console.error('오류 상세:', {
      message: error.message,
      code: error.code,
      status: error.response?.status,
      statusText: error.response?.statusText,
      data: error.response?.data
    })
    
    // processInicisPayment 내부에서 이미 alert가 표시된 경우를 제외하고 alert 표시
    if (!error.message || (!error.message.includes('이니시스') && !error.message.includes('결제 시스템'))) {
      let errorMsg = '결제 처리 중 오류가 발생했습니다. 다시 시도해주세요.'
      
      if (error.code === 'ECONNABORTED' || error.message?.includes('timeout')) {
        errorMsg = '요청 시간이 초과되었습니다. 잠시 후 다시 시도해주세요.'
      } else if (error.response?.status === 502 || error.response?.status === 503 || error.response?.status === 504) {
        errorMsg = '서버가 일시적으로 과부하 상태입니다. 잠시 후 다시 시도해주세요.'
      } else if (error.response?.data?.error) {
        errorMsg = error.response.data.error
      } else if (error.message) {
        errorMsg = error.message
      }
      
      alert(`❗ ${errorMsg}`)
    }
    if (processing.value) {
      processing.value = false
    }
  }
}

// 이니시스 스크립트 동적 로드 (단순화된 버전)
const loadInicisScript = () => {
  return new Promise((resolve, reject) => {
    const scriptUrl = 'https://stdpay.inicis.com/stdjs/INIStdPay.js'
    const timeout = 15000 // 15초 타임아웃
    let resolved = false
    
    // 객체 확인 함수
    const checkInicisObjects = () => {
      if (typeof window.INIStdPay !== 'undefined' && window.INIStdPay && typeof window.INIStdPay.pay === 'function') {
        return true
      }
      if (typeof window.INIStd !== 'undefined' && window.INIStd && typeof window.INIStd.pay === 'function') {
        return true
      }
      return false
    }

    console.log('🔍 이니시스 스크립트 로드 시작:', window.location.host)
    
    // 1단계: 이미 로드되어 있는지 확인
    if (checkInicisObjects()) {
      console.log('✅ 이니시스 스크립트 이미 로드됨')
      resolve()
      return
    }
    
    // 2단계: 전역 로드 함수 사용 (있으면)
    if (typeof window.loadInicisScriptGlobal === 'function') {
      console.log('📥 전역 스크립트 로드 함수 사용...')
      window.loadInicisScriptGlobal()
        .then(() => {
          if (checkInicisObjects()) {
            console.log('✅ 전역 함수로 스크립트 로드 완료')
            if (!resolved) {
              resolved = true
              resolve()
            }
          } else {
            console.warn('⚠️ 전역 함수 완료 후에도 객체를 찾을 수 없음, 직접 로드 시도')
            loadDirectly()
          }
        })
        .catch((error) => {
          console.error('❌ 전역 스크립트 로드 실패:', error.message)
          loadDirectly()
        })
      return
    }
    
    // 3단계: 직접 로드
    loadDirectly()
    
    function loadDirectly() {
      console.log('📥 이니시스 스크립트 직접 로드 시작...')
      
      // 기존 스크립트 확인
      const existingScript = document.querySelector('script[src*="INIStdPay.js"]')
      if (existingScript && (existingScript.complete || existingScript.readyState === 'complete')) {
        // 기존 스크립트가 완료되었으면 객체 확인 (최대 2초)
        let checkCount = 0
        const checkInterval = setInterval(() => {
          checkCount++
          if (checkInicisObjects()) {
            clearInterval(checkInterval)
            if (!resolved) {
              resolved = true
              console.log('✅ 기존 스크립트에서 객체 확인됨')
              resolve()
            }
          } else if (checkCount >= 20) {
            clearInterval(checkInterval)
            console.warn('⚠️ 기존 스크립트에서 객체를 찾을 수 없음, 새로 로드')
            createNewScript()
          }
        }, 100)
        return
      }
      
      // 새 스크립트 생성
      createNewScript()
    }
    
    function createNewScript() {
      console.log('📥 새 스크립트 생성 중...')
      
      const script = document.createElement('script')
      script.src = scriptUrl
      script.charset = 'UTF-8'
      script.async = false
      script.crossOrigin = 'anonymous'
      
      let timeoutId = null
      let checkInterval = null
      
      // 타임아웃 설정
      timeoutId = setTimeout(() => {
        if (!resolved) {
          resolved = true
          if (checkInterval) clearInterval(checkInterval)
          script.remove()
          reject(new Error('이니시스 결제 시스템을 불러올 수 없습니다. 페이지를 새로고침해주세요.'))
        }
      }, timeout)
      
      script.onload = () => {
        if (resolved) return
        
        // 객체 확인 (최대 5초)
        let checkCount = 0
        checkInterval = setInterval(() => {
          checkCount++
          if (checkInicisObjects()) {
            clearInterval(checkInterval)
            if (timeoutId) clearTimeout(timeoutId)
            if (!resolved) {
              resolved = true
              console.log('✅ 이니시스 스크립트 로드 완료')
              resolve()
            }
          } else if (checkCount >= 50) {
            clearInterval(checkInterval)
            if (timeoutId) clearTimeout(timeoutId)
            if (!resolved) {
              resolved = true
              reject(new Error('이니시스 결제 시스템을 불러올 수 없습니다. 페이지를 새로고침해주세요.'))
            }
          }
        }, 100)
      }
      
      script.onerror = () => {
        if (resolved) return
        resolved = true
        if (timeoutId) clearTimeout(timeoutId)
        if (checkInterval) clearInterval(checkInterval)
        script.remove()
        reject(new Error('이니시스 결제 시스템을 불러올 수 없습니다. 네트워크 연결을 확인하고 페이지를 새로고침해주세요.'))
      }
      
      try {
        document.head.appendChild(script)
        console.log('📝 스크립트 태그 추가 완료')
      } catch (e) {
        if (timeoutId) clearTimeout(timeoutId)
        resolved = true
        reject(new Error('이니시스 결제 시스템을 불러올 수 없습니다. 페이지를 새로고침해주세요.'))
      }
    }
  })
}

// 이니시스 결제 처리
const processInicisPayment = async (orderId, paymentId, inicisParams = null) => {
  const paymentStartTime = Date.now()
  const getTimestamp = () => `[${new Date().toISOString()}]`
  
  console.log(`${getTimestamp()} 🚀 [processInicisPayment] 이니시스 결제 처리 시작`)
  console.log(`${getTimestamp()} 📋 [processInicisPayment] 파라미터:`, {
    orderId,
    paymentId,
    hasInicisParams: !!inicisParams,
    environment: `${window.location.protocol}//${window.location.host}`
  })
  
  // 이니시스 스크립트 로드 시도 (최대 3회 재시도)
  let loadAttempts = 0
  const maxLoadAttempts = 3
  let lastError = null
  
  // 객체 확인 함수 (상세)
  const checkInicisObjectsDetailed = () => {
    const result = {
      found: false,
      details: {}
    }
    const possibleNames = ['INIStdPay', 'INIStd', 'INIpayStandard']
    
    for (const name of possibleNames) {
      const obj = window[name]
      result.details[name] = {
        exists: typeof obj !== 'undefined',
        isObject: typeof obj === 'object' && obj !== null,
        hasPay: typeof obj?.pay === 'function',
        type: typeof obj
      }
      
      if (obj && typeof obj === 'object' && typeof obj.pay === 'function') {
        result.found = true
        result.foundName = name
      }
    }
    return result
  }
  
  // 객체 확인 함수
  const checkInicisObjects = () => {
    if (typeof window.INIStdPay !== 'undefined' && window.INIStdPay && typeof window.INIStdPay.pay === 'function') {
      return true
    }
    if (typeof window.INIStd !== 'undefined' && window.INIStd && typeof window.INIStd.pay === 'function') {
      return true
    }
    return false
  }
  
  // 먼저 즉시 확인
  const initialCheck = checkInicisObjectsDetailed()
  console.log(`${getTimestamp()} 🔍 [processInicisPayment] 초기 객체 확인:`, initialCheck)
  
  if (checkInicisObjects()) {
    const elapsed = ((Date.now() - paymentStartTime) / 1000).toFixed(2)
    console.log(`${getTimestamp()} ✅ [processInicisPayment] 이니시스 스크립트가 이미 로드되어 있음 (${elapsed}초)`)
  } else {
    // 전역 로드 함수가 있으면 우선 사용 (더 안정적)
    const hasGlobalFunction = typeof window.loadInicisScriptGlobal === 'function'
    const globalState = {
      loading: window._inicisScriptLoading,
      loaded: window._inicisScriptLoaded,
      hasPromise: !!window._inicisScriptLoadPromise
    }
    console.log(`${getTimestamp()} 🔍 [processInicisPayment] 전역 함수 상태:`, {
      exists: hasGlobalFunction,
      ...globalState
    })
    
    if (hasGlobalFunction) {
      console.log(`${getTimestamp()} 📥 [processInicisPayment] 전역 스크립트 로드 함수 우선 사용...`)
      const globalStartTime = Date.now()
      
      try {
        await window.loadInicisScriptGlobal()
        const globalElapsed = ((Date.now() - globalStartTime) / 1000).toFixed(2)
        const checkResult = checkInicisObjectsDetailed()
        console.log(`${getTimestamp()} 🔍 [processInicisPayment] 전역 함수 완료 (${globalElapsed}초):`, checkResult)
        
        if (checkInicisObjects()) {
          const totalElapsed = ((Date.now() - paymentStartTime) / 1000).toFixed(2)
          console.log(`${getTimestamp()} ✅ [processInicisPayment] 전역 스크립트 로드 함수로 로드 완료 (${totalElapsed}초)`)
        } else {
          console.warn(`${getTimestamp()} ⚠️ [processInicisPayment] 전역 스크립트 로드 후에도 객체를 찾을 수 없음, 일반 로드 함수 사용`)
        }
      } catch (globalError) {
        const globalElapsed = ((Date.now() - globalStartTime) / 1000).toFixed(2)
        console.error(`${getTimestamp()} ❌ [processInicisPayment] 전역 스크립트 로드 함수 실패 (${globalElapsed}초):`, {
          message: globalError.message,
          stack: globalError.stack,
          name: globalError.name
        })
        // 전역 함수 실패 시 일반 로드 함수 사용
      }
    } else {
      console.warn(`${getTimestamp()} ⚠️ [processInicisPayment] 전역 로드 함수가 없음, 일반 로드 함수 사용`)
    }
    
    // 전역 함수가 없거나 실패한 경우 일반 로드 시도
    if (!checkInicisObjects()) {
      // 스크립트 로드 시도
      while (loadAttempts < maxLoadAttempts) {
        try {
          loadAttempts++
          const attemptStartTime = Date.now()
          console.log(`${getTimestamp()} ⏳ [processInicisPayment] 이니시스 스크립트 로드 시도 ${loadAttempts}/${maxLoadAttempts}...`)
          
          // 재시도 전 대기
          if (loadAttempts > 1) {
            console.log(`${getTimestamp()} ⏸️ [processInicisPayment] 재시도 전 2초 대기...`)
            await new Promise(resolve => setTimeout(resolve, 2000))
          }
          
          await loadInicisScript()
          
          // 로드 후 객체 확인
          const checkResult = checkInicisObjectsDetailed()
          const attemptElapsed = ((Date.now() - attemptStartTime) / 1000).toFixed(2)
          console.log(`${getTimestamp()} 🔍 [processInicisPayment] 로드 시도 ${loadAttempts} 완료 (${attemptElapsed}초):`, checkResult)
          
          if (checkInicisObjects()) {
            const totalElapsed = ((Date.now() - paymentStartTime) / 1000).toFixed(2)
            console.log(`${getTimestamp()} ✅ [processInicisPayment] 이니시스 스크립트 로드 완료 (전체 ${totalElapsed}초)`)
            break
          } else {
            throw new Error('스크립트는 로드되었지만 INIStdPay 객체를 찾을 수 없습니다.')
          }
        } catch (error) {
          const attemptElapsed = ((Date.now() - Date.now()) / 1000).toFixed(2)
          console.error(`${getTimestamp()} ❌ [processInicisPayment] 이니시스 스크립트 로드 시도 ${loadAttempts} 실패:`, {
            message: error.message,
            stack: error.stack,
            name: error.name,
            elapsed: attemptElapsed + '초'
          })
          lastError = error
          
          if (loadAttempts >= maxLoadAttempts) {
            const totalElapsed = ((Date.now() - paymentStartTime) / 1000).toFixed(2)
            const finalCheck = checkInicisObjectsDetailed()
            console.error(`${getTimestamp()} ❌ [processInicisPayment] 최종 실패 (전체 ${totalElapsed}초, ${loadAttempts}회 시도)`)
            console.error(`${getTimestamp()} 📋 [processInicisPayment] 최종 객체 확인:`, finalCheck)
            
            // 에러 메시지에서 실패 단계 추출
            let failedStep = '알 수 없음'
            let stepDetails = ''
            
            if (error.message.includes('타임아웃')) {
              failedStep = '4단계: 스크립트 로드 타임아웃'
              stepDetails = '스크립트 파일을 다운로드하는 중 30초 내에 완료되지 않았습니다.\n- 네트워크 연결이 느리거나 불안정할 수 있습니다.\n- 방화벽이나 보안 소프트웨어가 차단했을 수 있습니다.'
            } else if (error.message.includes('네트워크 오류') || error.message.includes('로드 실패')) {
              failedStep = '4단계: 스크립트 파일 다운로드 실패'
              stepDetails = '스크립트 파일을 서버에서 가져오지 못했습니다.\n- 네트워크 연결을 확인해주세요.\n- 브라우저 개발자 도구(F12) → Network 탭에서 INIStdPay.js 파일 상태를 확인해주세요.'
            } else if (error.message.includes('객체를 찾을 수 없음')) {
              failedStep = '4단계: 스크립트 로드 후 객체 초기화 실패'
              stepDetails = '스크립트는 로드되었지만 INIStdPay 객체가 생성되지 않았습니다.\n- 스크립트 파일이 손상되었거나 호환성 문제가 있을 수 있습니다.\n- 브라우저 콘솔에서 추가 에러 메시지를 확인해주세요.'
            } else if (error.message.includes('전역')) {
              failedStep = '2단계: 전역 로드 함수 실패'
              stepDetails = '페이지 로드 시 생성된 전역 스크립트 로드 함수가 실패했습니다.'
            } else {
              failedStep = '일반 로드 함수 실패'
              stepDetails = error.message
            }
            
            const errorMessage = `이니시스 결제 시스템을 불러올 수 없습니다.\n\n페이지를 새로고침해주세요. (F5 또는 Ctrl+R)\n\n문제가 계속되면:\n- 브라우저 개발자 도구(F12) → Network 탭에서 INIStdPay.js 파일 확인\n- 네트워크 연결 상태 확인`
            
            console.error(`${getTimestamp()} ❌ 이니시스 스크립트 로드 실패 (${loadAttempts}회 시도, ${totalElapsed}초)`)
            alert(errorMessage)
            throw error
          }
        }
      }
      
      // 최종 확인
      const finalCheck = checkInicisObjectsDetailed()
      console.log(`${getTimestamp()} 🔍 [processInicisPayment] 최종 객체 확인:`, finalCheck)
      
      if (!checkInicisObjects()) {
        const totalElapsed = ((Date.now() - paymentStartTime) / 1000).toFixed(2)
        console.error(`${getTimestamp()} ❌ [processInicisPayment] 최종 확인 실패 (${totalElapsed}초)`)
        
        const errorMessage = `이니시스 결제 시스템을 불러올 수 없습니다.\n\n페이지를 새로고침해주세요. (F5 또는 Ctrl+R)`
        
        console.error(`${getTimestamp()} ❌ 최종 객체 확인 실패 (${loadAttempts}회 시도, ${totalElapsed}초)`)
        alert(errorMessage)
        throw lastError || new Error('이니시스 스크립트 로드 후에도 객체를 찾을 수 없습니다.')
      }
    }
  }
  
  const totalElapsed = ((Date.now() - paymentStartTime) / 1000).toFixed(2)
  console.log(`${getTimestamp()} ✅ [processInicisPayment] 스크립트 로드 단계 완료 (${totalElapsed}초)`)

  // 이니시스 결제 객체 확인 (INIStdPay 우선, 호환성을 위해 INIStd도 확인)
  const inicisPay = window.INIStdPay || window.INIStd || window.INIpayStandard
  
  if (!inicisPay || typeof inicisPay.pay !== 'function') {
    const totalElapsed = ((Date.now() - paymentStartTime) / 1000).toFixed(2)
    const finalCheck = checkInicisObjectsDetailed()
    
    console.error(`${getTimestamp()} ❌ [processInicisPayment] 결제 객체 확인 실패 (${totalElapsed}초)`)
    console.error(`${getTimestamp()} 📋 [processInicisPayment] 객체 상태:`, {
      INIStdPay: typeof window.INIStdPay,
      INIStd: typeof window.INIStd,
      INIpayStandard: typeof window.INIpayStandard,
      details: finalCheck.details
    })
    
    const errorMessage = `이니시스 결제 시스템을 불러올 수 없습니다.\n\n페이지를 새로고침해주세요. (F5 또는 Ctrl+R)`
    
    console.error(`${getTimestamp()} ❌ 결제 객체 확인 실패 (${totalElapsed}초)`)
    const error = new Error('이니시스 결제 시스템을 불러올 수 없습니다.')
    alert(errorMessage)
    throw error
  }
  
  console.log('✅ 이니시스 결제 객체 확인 완료:', {
    INIStdPay: typeof window.INIStdPay,
    INIStd: typeof window.INIStd,
    payFunction: typeof inicisPay.pay
  })

  const userName = sessionStorage.getItem('userName') || '홍길동'
  const userEmail = sessionStorage.getItem('userEmail') || ''
  
  // 백엔드에서 받은 이니시스 파라미터 사용 (없으면 환경변수에서 가져오기)
  const mKey = inicisParams?.mKey || import.meta.env.VITE_INICIS_MKEY
  const mid = inicisParams?.mid || import.meta.env.VITE_INICIS_MID
  const timestamp = inicisParams?.timestamp || Date.now()
  const signature = inicisParams?.signature || ''
  const verification = inicisParams?.verification || ''
  const version = inicisParams?.version || '1.0'
  const use_chkfake = inicisParams?.use_chkfake || 'Y'
  
  if (!mKey || !mid) {
    console.error('이니시스 환경변수 확인:', { mKey, mid })
    const error = new Error('이니시스 결제 설정이 완료되지 않았습니다. 환경변수를 확인해주세요.')
    alert(error.message)
    throw error
  }
  
  // 결제 금액 계산
  const amountMap = {
    single: 10000,
    monthly: 30000,
    yearly: 120000
  }
  const amount = amountMap[selectedOption.value] || 10000
  
  // 이니시스 결제 파라미터 설정
  // 참고: 이니시스 결제 파라미터는 모든 값이 문자열이어야 함
  const productNameMap = {
    single: 'AI 진단 1회',
    monthly: 'AI 진단 월간',
    yearly: 'AI 진단 년간'
  }
  const productName = productNameMap[selectedOption.value] || 'AI 진단 1회'
  
  // Flask 백엔드 URL 설정
  const backendUrl = import.meta.env.VITE_API_URL || 'http://localhost:5000'
  
  // gopaymethod: 예제 형식으로 여러 결제 수단 허용 (Card:DirectBank:VBank:HPP)
  // 선택된 결제 수단에 따라 우선순위 설정
  let gopaymethod = 'Card:DirectBank:VBank:HPP' // 기본값: 모든 결제 수단 허용
  if (selectedMethod.value === 'card') {
    gopaymethod = 'Card:DirectBank:VBank:HPP' // 카드 우선
  } else if (selectedMethod.value === 'auto') {
    gopaymethod = 'DirectBank:Card:VBank:HPP' // 계좌이체 우선
  }
  
  const payParams = {
    version: version,
    gopaymethod: gopaymethod,
    mid: mid,
    oid: String(orderId), // 주문번호
    price: String(amount),
    timestamp: String(timestamp),
    signature: signature,
    verification: verification,
    mKey: mKey,
    use_chkfake: use_chkfake,
    currency: 'WON',
    goodname: productName,
    buyername: userName || '홍길동',
    buyertel: '',
    buyeremail: userEmail || 'test@example.com',
    // acceptmethod: 예제 참조 - 결제 옵션 설정
    acceptmethod: 'HPP(1):va_receipt:below1000:centerCd(Y)',
    // 이니시스 보안 정책: returnUrl의 도메인은 요청 페이지의 도메인과 동일해야 함
    // 프론트엔드로 설정하고, POST 요청은 Vite 프록시를 통해 Flask로 전달
    returnUrl: `${window.location.origin}/payment/callback?payment_id=${paymentId}&pg_provider=inicis`,
    closeUrl: `${window.location.origin}/payment/close`
  }
  
  console.log('📋 이니시스 결제 파라미터:', payParams)

  try {
    // 이니시스 결제를 위한 form 요소 확인 및 생성 (비동기)
    await ensureInicisForm()
    
    // DOM 업데이트 대기
    await nextTick()
    
    // form 요소가 제대로 존재하는지 다시 확인
    const inicisForm = document.getElementById('INIpayForm')
    if (!inicisForm) {
      console.error('❌ INIpayForm을 찾을 수 없습니다')
      throw new Error('결제 폼을 생성할 수 없습니다. 페이지를 새로고침해주세요.')
    }
    
    // form이 실제로 body에 있는지 확인
    if (!document.body.contains(inicisForm)) {
      console.error('❌ INIpayForm이 body에 없습니다. 다시 추가합니다.')
      document.body.appendChild(inicisForm)
      await nextTick()
    }
    
        console.log('✅ INIpayForm 확인 완료:', {
          id: inicisForm.id,
          name: inicisForm.name,
          inBody: document.body.contains(inicisForm),
          parentNode: inicisForm.parentNode?.tagName
        })
        
        // form 속성 강제 설정 (이니시스가 요구하는 형식)
        // action 속성을 완전히 제거하거나 빈 문자열로 설정
        if (inicisForm.hasAttribute('action')) {
          inicisForm.removeAttribute('action')
        }
        inicisForm.setAttribute('action', '') // 빈 문자열로 명시적 설정
        inicisForm.action = '' // JavaScript 속성도 빈 문자열로 설정
        inicisForm.target = '_blank'
        inicisForm.method = 'post'
        
        // form이 document.forms에 등록되어 있는지 확인
        const formInDocumentCheck = document.forms['INIpayForm'] || Array.from(document.forms).find(f => f.id === 'INIpayForm' || f.name === 'INIpayForm')
        
        // 전역 변수로도 등록 (이니시스가 찾을 수 있도록)
        if (!window.INIpayForm) {
          window.INIpayForm = inicisForm
        }
        if (!window['INIpayForm']) {
          window['INIpayForm'] = inicisForm
        }
        
        // form의 input 필드에 파라미터 값 설정 (이니시스가 form을 통해 접근할 수 있도록)
        const updateFormInputs = (form, params) => {
      const setInputValue = (name, value) => {
        const input = form.querySelector(`input[name="${name}"]`) || form.querySelector(`#${name}`)
        if (input) {
          input.value = value || ''
        } else {
          // input이 없으면 생성
          const newInput = document.createElement('input')
          newInput.type = 'hidden'
          newInput.name = name
          newInput.id = name
          newInput.value = value || ''
          form.appendChild(newInput)
        }
      }
      
      // 파라미터를 form의 input 필드에 설정 (이니시스 필수 필드 모두 포함)
      setInputValue('version', params.version || '1.0')
      setInputValue('gopaymethod', params.gopaymethod)
      setInputValue('mid', params.mid)
      setInputValue('oid', params.oid || params.orderNumber)
      setInputValue('price', params.price)
      setInputValue('timestamp', params.timestamp)
      setInputValue('signature', params.signature)
      setInputValue('verification', params.verification)
      setInputValue('mKey', params.mKey)
      setInputValue('use_chkfake', params.use_chkfake || 'Y')
      setInputValue('currency', params.currency || 'WON')
      setInputValue('goodname', params.goodname || params.productName)
      setInputValue('buyername', params.buyername || params.buyerName)
      setInputValue('buyertel', params.buyertel || '')
      setInputValue('buyeremail', params.buyeremail || params.buyerEmail)
      setInputValue('acceptmethod', params.acceptmethod || 'HPP(1):va_receipt:below1000:centerCd(Y)')
      setInputValue('returnUrl', params.returnUrl)
      setInputValue('closeUrl', params.closeUrl)
    }
    
    // form의 input 필드 업데이트
    updateFormInputs(inicisForm, payParams)
    
    // 추가 대기 시간 (이니시스 스크립트가 form을 찾을 시간 확보)
    await new Promise(resolve => setTimeout(resolve, 200))
    
    // 이니시스 결제 창 열기 (비동기 함수가 아니므로 await 불필요)
    // 결제 창이 열리면 processing 상태를 해제해야 함
    console.log('🚀 이니시스 결제 위젯 호출:', payParams)
    console.log('📋 form input 필드 수:', inicisForm.querySelectorAll('input').length)
    
    // 이니시스 결제 객체 재확인 (스크립트 로드 후 최종 확인)
    let finalInicisPay = window.INIStdPay || window.INIStd || window.INIpayStandard
    
    // 객체가 없으면 잠시 대기 후 재확인
    if (!finalInicisPay || typeof finalInicisPay.pay !== 'function') {
      console.warn('⚠️ 이니시스 객체를 찾을 수 없음. 잠시 대기 후 재확인...')
      await new Promise(resolve => setTimeout(resolve, 500))
      finalInicisPay = window.INIStdPay || window.INIStd || window.INIpayStandard
    }
    
    if (!finalInicisPay || typeof finalInicisPay.pay !== 'function') {
      const errorMsg = '이니시스 결제 객체를 찾을 수 없습니다. 페이지를 새로고침해주세요.'
      console.error('❌ 이니시스 결제 객체 확인 실패:', {
        INIStdPay: typeof window.INIStdPay,
        INIStd: typeof window.INIStd,
        INIpayStandard: typeof window.INIpayStandard,
        finalInicisPay: typeof finalInicisPay,
        INIStdPayExists: !!window.INIStdPay,
        INIStdExists: !!window.INIStd,
        INIStdPayType: typeof window.INIStdPay,
        INIStdType: typeof window.INIStd
      })
      throw new Error(errorMsg)
    }
    
    console.log('✅ 이니시스 결제 객체 최종 확인 완료:', {
      INIStdPay: !!window.INIStdPay,
      INIStd: !!window.INIStd,
      INIpayStandard: !!window.INIpayStandard,
      payFunction: typeof finalInicisPay.pay
    })
    
    // INIStd.pay 호출 전에 form이 전역으로 접근 가능한지 확인
    // 이니시스 스크립트가 form을 찾을 수 있도록 window 객체에 참조 추가
    if (!window.INIpayForm) {
      window.INIpayForm = inicisForm
      console.log('✅ window.INIpayForm에 form 참조 추가')
    }
    
    // form이 document.forms에 등록되어 있는지 확인
    const formInDocument = Array.from(document.forms).find(f => f.id === 'INIpayForm')
    if (!formInDocument) {
      console.warn('⚠️ form이 document.forms에 없습니다. 다시 확인합니다.')
    }
    
    try {
      console.log('📞 이니시스 결제 호출 시작...')
      console.log('📋 이니시스 결제 객체:', {
        INIStdPay: !!window.INIStdPay,
        INIStd: !!window.INIStd,
        INIpayStandard: !!window.INIpayStandard,
        payFunction: typeof inicisPay.pay
      })
      
      // form 속성 최종 확인 및 강제 설정 (이니시스가 요구하는 형식)
      // action 속성을 완전히 제거하거나 빈 문자열로 설정
      if (inicisForm.hasAttribute('action')) {
        inicisForm.removeAttribute('action')
      }
      inicisForm.setAttribute('action', '') // 빈 문자열로 명시적 설정
      inicisForm.action = '' // JavaScript 속성도 빈 문자열로 설정
      inicisForm.target = '_blank'
      inicisForm.method = 'post'
      
      // form이 모든 방식으로 접근 가능한지 확인
      const formById = document.getElementById('INIpayForm')
      const formByName = document.forms['INIpayForm']
      const formByQuery = document.querySelector('#INIpayForm')
      
      console.log('📋 form 최종 확인:', {
        id: inicisForm.id,
        name: inicisForm.name,
        method: inicisForm.method,
        action: inicisForm.action,
        target: inicisForm.target,
        inBody: document.body.contains(inicisForm),
        inDocumentForms: !!formInDocument,
        // 이니시스가 찾을 수 있는 모든 방법 재확인
        byId: !!document.getElementById('INIpayForm'),
        byName: !!document.forms['INIpayForm'],
        windowINIpayForm: !!window.INIpayForm
      })
      
      // 이니시스 결제 호출 전에 form이 모든 방식으로 접근 가능한지 확인
      if (!formById) {
        throw new Error('INIpayForm을 getElementById로 찾을 수 없습니다.')
      }
      if (!formByName) {
        console.warn('⚠️ document.forms["INIpayForm"]로 찾을 수 없습니다.')
      }
      
      // action 속성이 빈 문자열인지 최종 확인
      if (inicisForm.action && inicisForm.action !== '' && !inicisForm.action.includes('stdpay.inicis.com')) {
        console.warn('⚠️ form.action이 예상과 다릅니다:', inicisForm.action)
        inicisForm.removeAttribute('action')
        inicisForm.setAttribute('action', '')
        inicisForm.action = ''
      }
      
      // form의 action을 이니시스 결제 URL로 설정하지 않음 (이니시스가 자동으로 처리)
      // form id만 전달하여 결제 팝업 호출
      console.log('🚀 이니시스 결제 팝업 호출 시작:', 'INIpayForm')
      console.log('📋 호출 전 form 최종 상태:', {
        id: inicisForm.id,
        name: inicisForm.name,
        action: inicisForm.action,
        method: inicisForm.method,
        target: inicisForm.target,
        inputCount: inicisForm.querySelectorAll('input').length
      })
      
      // 이니시스 pay 함수 호출 (동기 함수이므로 await 불필요)
      try {
        // 최종 확인: pay 함수가 존재하는지 다시 확인
        if (!finalInicisPay || typeof finalInicisPay.pay !== 'function') {
          throw new Error('이니시스 결제 pay 함수를 찾을 수 없습니다.')
        }
        
        const result = finalInicisPay.pay('INIpayForm')
        console.log('✅ 이니시스 결제 팝업 호출 완료. 반환값:', result)
        
        // 짧은 대기 후 에러 확인 (이니시스가 내부적으로 에러를 던질 수 있음)
        await new Promise(resolve => setTimeout(resolve, 100))
        
        console.log('✅ 결제창 열기 성공 (에러 없음)')
      } catch (payCallError) {
        console.error('❌ inicisPay.pay() 호출 중 에러 발생:', payCallError)
        throw payCallError
      }
      
      // 팝업 차단 확인 (간접적)
      setTimeout(() => {
        console.log('ℹ️ 결제창이 열렸습니다. 팝업이 보이지 않으면 브라우저 팝업 차단 설정을 확인해주세요.')
      }, 200)
      
      // 결제 창이 열렸는지 확인 (팝업 차단 여부 체크)
      // 주의: 팝업 차단을 확인하는 것은 어렵지만, 사용자에게 안내할 수 있음
      setTimeout(() => {
        // 팝업이 열렸는지 간접적으로 확인 (실제로는 확인하기 어려움)
        console.log('ℹ️ 결제 창이 열렸습니다. 팝업이 차단되었다면 브라우저 설정을 확인해주세요.')
      }, 500)
    } catch (payError) {
      console.error('❌ 이니시스 결제 호출 오류:', payError)
      console.error('❌ 오류 상세:', {
        message: payError.message,
        stack: payError.stack,
        formExists: !!document.getElementById('INIpayForm'),
        formInBody: document.body.contains(inicisForm),
        formInDocumentForms: !!formInDocument
      })
      
      // "form 객체를 찾을 수 없습니다" 오류인 경우 추가 처리
      if (payError.message && (payError.message.includes('form') || payError.message.includes('Form'))) {
        console.error('❌ form 관련 오류 감지. form을 다시 생성하고 재시도합니다...')
        
        // form을 다시 생성하고 재시도
        try {
          await ensureInicisForm()
          await nextTick()
          await new Promise(resolve => setTimeout(resolve, 300))
          
          const retryForm = document.getElementById('INIpayForm')
          if (retryForm && document.body.contains(retryForm)) {
            console.log('🔄 결제 재시도...')
            const retryInicisPay = window.INIStdPay || window.INIStd || window.INIpayStandard
            if (retryInicisPay && typeof retryInicisPay.pay === 'function') {
              retryInicisPay.pay('INIpayForm')
            } else {
              throw new Error('이니시스 결제 객체를 찾을 수 없습니다.')
            }
          } else {
            throw new Error('form 재생성 실패')
          }
        } catch (retryError) {
          console.error('❌ 재시도 실패:', retryError)
          throw payError // 원래 오류를 throw
        }
      } else {
        throw payError
      }
    }
    
    // 결제 창이 열렸으므로 processing 상태 해제
    // (결제 완료/취소는 returnUrl/closeUrl에서 처리됨)
    processing.value = false
  } catch (error) {
    const totalElapsed = ((Date.now() - paymentStartTime) / 1000).toFixed(2)
    console.error(`${getTimestamp()} ❌ [processInicisPayment] 결제 창 열기 오류 (${totalElapsed}초):`, {
      message: error.message,
      stack: error.stack,
      name: error.name
    })
    processing.value = false
    
    const errorMessage = `이니시스 결제 처리 중 오류가 발생했습니다.\n\n페이지를 새로고침해주세요. (F5 또는 Ctrl+R)`
    
    console.error(`${getTimestamp()} ❌ 결제 창 열기 오류 (${totalElapsed}초):`, error.message)
    alert(errorMessage)
    throw error
  }
}

// 나이스페이 결제 처리 (제거됨 - 사용하지 않음)
// const processNicepayPayment = async (orderId, paymentId) => {
//   // 나이스페이 결제 위젯 호출
//   if (typeof window.nicepay === 'undefined') {
//     alert('나이스페이 결제 시스템을 불러올 수 없습니다. 페이지를 새로고침해주세요.')
//     return
//   }
//
//   window.nicepay.Pay({
//     mode: import.meta.env.VITE_NICEPAY_MODE || 'development',
//     clientId: import.meta.env.VITE_NICEPAY_CLIENT_ID || '',
//     method: selectedMethod.value === 'card' ? 'CARD' : selectedMethod.value === 'auto' ? 'BANK' : 'CELLPHONE',
//     orderId: orderId,
//     amount: 10000,
//     goodsName: selectedOption.value === 'single' ? 'AI 진단 1회' : 'AI 진단 월간',
//     returnUrl: `${window.location.origin}/payment/callback?payment_id=${paymentId}&pg_provider=nicepay`,
//     errorUrl: `${window.location.origin}/payment/error?payment_id=${paymentId}`
//   })
// }

// 토스페이먼츠 결제 처리
const processTossPayment = async (orderId, paymentId) => {
  // 토스페이먼츠 결제 위젯 호출
  if (typeof window.TossPayments === 'undefined') {
    alert('토스페이먼츠 결제 시스템을 불러올 수 없습니다. 페이지를 새로고침해주세요.')
    return
  }

  const clientKey = import.meta.env.VITE_TOSS_CLIENT_KEY || 'test_ck_...'
  const widgetClient = window.TossPayments(clientKey)
  
  const paymentMethod = selectedMethod.value === 'card' ? '카드' : 
                        selectedMethod.value === 'auto' ? '계좌이체' : '휴대폰'
  
  // 결제 금액 계산
  const amountMap = {
    single: 10000,
    monthly: 30000,
    yearly: 120000
  }
  const amount = amountMap[selectedOption.value] || 10000
  
  // 상품명
  const productNameMap = {
    single: 'AI 진단 1회',
    monthly: 'AI 진단 월간',
    yearly: 'AI 진단 년간'
  }
  const orderName = productNameMap[selectedOption.value] || 'AI 진단 1회'
  
  try {
    await widgetClient.requestPayment(paymentMethod, {
      amount: amount,
      orderId: orderId,
      orderName: orderName,
      successUrl: `${window.location.origin}/payment/callback?payment_id=${paymentId}&pg_provider=toss`,
      failUrl: `${window.location.origin}/payment/error?payment_id=${paymentId}`
    })
  } catch (error) {
    console.error('토스페이먼츠 결제 오류:', error)
    alert('결제 처리 중 오류가 발생했습니다: ' + error.message)
    processing.value = false
  }
}
</script>

<style scoped>
.payment-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
}

.payment-content {
  background: white;
  border-radius: 12px;
  width: 90%;
  max-width: 500px;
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

.payment-content.dragging {
  transition: none;
}

.payment-header {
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

.payment-header .close-btn {
  cursor: pointer; /* 닫기 버튼은 포인터 커서 */
}

.payment-header h3 {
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

.payment-body {
  padding: 20px;
  overflow-y: auto;
  flex: 1;
  /* 텍스트 선택 및 복사 가능 */
  -webkit-user-select: text;
  -moz-user-select: text;
  -ms-user-select: text;
  user-select: text;
}

.payment-options {
  margin-bottom: 30px;
}

.payment-option {
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  padding: 15px;
  margin-bottom: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.payment-option:hover {
  border-color: #D4AF37;
  background: rgba(212, 175, 55, 0.05);
}

.payment-option.selected {
  border-color: #D4AF37;
  background: rgba(212, 175, 55, 0.1);
}

.option-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.option-header label {
  flex: 1;
  font-weight: 600;
  font-size: 16px;
  color: #2c3e50;
  cursor: pointer;
}

.price {
  font-size: 18px;
  font-weight: 700;
  color: #D4AF37;
}

.price-note {
  font-size: 14px;
  font-weight: 500;
  color: #999;
  margin-left: 5px;
}

.option-desc {
  margin: 0;
  font-size: 14px;
  color: #666;
  padding-left: 26px;
}

.payment-methods {
  margin-bottom: 30px;
}

.payment-methods h4 {
  margin: 0 0 15px 0;
  color: #2c3e50;
  font-size: 16px;
}

.method-options {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.method-option {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.method-option:hover {
  border-color: #D4AF37;
  background: rgba(212, 175, 55, 0.05);
}

.method-option.selected {
  border-color: #D4AF37;
  background: rgba(212, 175, 55, 0.1);
}

.method-option span {
  font-size: 15px;
  color: #2c3e50;
}

.payment-summary {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 15px;
  margin-top: 20px;
}

.summary-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 10px;
  font-size: 15px;
}

.summary-row:last-child {
  margin-bottom: 0;
  padding-top: 10px;
  border-top: 1px solid #e0e0e0;
  font-weight: 600;
}

.total-price {
  font-size: 18px;
  color: #D4AF37;
  font-weight: 700;
}

.payment-footer {
  display: flex;
  gap: 10px;
  padding: 20px;
  border-top: 1px solid #e0e0e0;
  background: white;
  border-radius: 0 0 12px 12px;
}

.cancel-btn,
.pay-btn {
  flex: 1;
  padding: 12px 20px;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.cancel-btn {
  background: #e0e0e0;
  color: #666;
}

.cancel-btn:hover {
  background: #d0d0d0;
}

.pay-btn {
  background: linear-gradient(135deg, #D4AF37 0%, #FFD700 100%);
  color: white;
}

.pay-btn:hover:not(:disabled) {
  background: linear-gradient(135deg, #C4A027 0%, #EFC700 100%);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(212, 175, 55, 0.3);
}

.pay-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>

