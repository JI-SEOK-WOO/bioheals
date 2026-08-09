<template>
  <!-- 페이지를 완전히 숨기고 백그라운드에서 처리 -->
  <div class="payment-callback" style="display: none;">
    <div class="callback-content">
      <div v-if="processing" class="processing">
        <div class="spinner"></div>
        <p>결제를 처리하고 있습니다...</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const route = useRoute()

const processing = ref(true)

onMounted(async () => {
  try {
    // 예제 참조: closeUrl 처리 (결제 창 닫기)
    if (route.path === '/payment/close') {
      // 예제 참조: INIStdPay_close.js 로드
      const script = document.createElement('script')
      script.src = 'https://stdpay.inicis.com/stdjs/INIStdPay_close.js'
      script.charset = 'UTF-8'
      document.head.appendChild(script)
      
      processing.value = false
      router.replace('/payment/error?reason=cancelled')
      return
    }
    
    // Flask에서 이니시스 POST 데이터를 GET 파라미터로 변환하여 리디렉션
    // URL 파라미터에서 결제 정보 가져오기
    const paymentId = route.query.payment_id
    // order_id를 우선적으로 사용하고, 없으면 orderNumber, oid, MOID 사용
    const orderId = route.query.order_id || route.query.orderId || route.query.orderNumber || route.query.oid || route.query.MOID
    const pgProvider = route.query.pg_provider || 'inicis'
    
    // 이니시스 결제 결과 파라미터 (Flask에서 GET 파라미터로 변환됨)
    const resultCode = route.query.resultCode || route.query.resultcode || ''
    const resultMsg = route.query.resultMsg || route.query.resultmsg || ''
    const tid = route.query.tid || route.query.TID || ''
    const moid = route.query.MOID || route.query.moid || ''
    
    console.log('📋 결제 콜백 수신:', {
      paymentId,
      orderId,
      pgProvider,
      resultCode,
      resultMsg,
      tid,
      moid,
      query: route.query
    })
    
    // payment_id와 order_id 모두 없으면 오류
    if (!paymentId && !orderId) {
      throw new Error('결제 정보가 없습니다. (payment_id와 order_id 모두 없음)')
    }

    // 예제 참조: resultCode가 "0000"이면 성공 (이미 백엔드에서 승인 요청 완료)
    // resultCode가 없거나 '0000'이면 성공으로 간주
    if (!resultCode || resultCode === '' || resultCode === '0000') {
      // 결제 승인 요청 (이니시스에서 받은 결제 정보를 백엔드로 전달, 타임아웃 및 재시도 로직 추가)
      let response = null
      const MAX_RETRIES = 3
      let retryCount = 0
      let lastError = null
      
      while (retryCount < MAX_RETRIES) {
        try {
          response = await axios.post('/api/payment/approve', {
            payment_id: paymentId,
            order_id: orderId,
            pg_provider: pgProvider,
            pg_tid: tid || orderId,
            payment_data: {
              ...route.query,
              resultCode: resultCode || '0000',
              resultMsg: resultMsg || '성공',
              tid,
              moid
            }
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
            console.warn(`⚠️ 결제 승인 실패 (${status || error.code}). ${delay/1000}초 후 재시도... (${retryCount}/${MAX_RETRIES})`)
            await new Promise(resolve => setTimeout(resolve, delay))
            continue
          } else {
            throw error // 재시도 불가능하거나 최대 횟수 초과 시 에러 throw
          }
        }
      }
      
      if (!response || !response.data) {
        throw lastError || new Error('결제 승인 응답이 없습니다.')
      }

      if (response.data.success) {
        console.log('✅ 결제 승인 완료, 문진 제출 시작...')
        
        // 결제 완료 후 문진 제출 (sessionStorage에 저장된 문진 데이터 사용)
        const pendingFormData = sessionStorage.getItem('pendingFormData')
        const pendingBodyArea = sessionStorage.getItem('pendingBodyArea')
        const pendingBodyPart = sessionStorage.getItem('pendingBodyPart')
        const pendingHealthCheckData = sessionStorage.getItem('pendingHealthCheckData')
        const pendingHealthCheckFiles = sessionStorage.getItem('pendingHealthCheckFiles')
        const pendingMedicalImageFiles = sessionStorage.getItem('pendingMedicalImageFiles')
        const pendingMedicalImageData = sessionStorage.getItem('pendingMedicalImageData')
        
        if (pendingFormData) {
          try {
            // 문진 데이터 복원
            const formData = JSON.parse(pendingFormData)
            formData.body_area = pendingBodyArea || ''
            formData.body_part = pendingBodyPart || ''
            
            // 건강검진 데이터 추가
            if (pendingHealthCheckData) {
              formData.health_check_data = JSON.parse(pendingHealthCheckData)
            }
            
            // 의료영상 데이터 추가
            if (pendingMedicalImageData) {
              formData.medical_image_data = JSON.parse(pendingMedicalImageData)
            }
            
            // 건강검진 파일이 있으면 FormData로 전송, 없으면 JSON으로 전송
            const token = sessionStorage.getItem('token')
            const headers = token ? { Authorization: `Bearer ${token}` } : {}
            
            let chatResponse
            const healthCheckFiles = pendingHealthCheckFiles ? JSON.parse(pendingHealthCheckFiles) : {}
            const hasHealthCheckFiles = Object.keys(healthCheckFiles).some(key => healthCheckFiles[key] && healthCheckFiles[key].length > 0)
            
            if (hasHealthCheckFiles) {
              // FormData로 전송 (건강검진 파일 포함)
              const healthCheckFormData = new FormData()
              
              // 건강검진 파일 추가
              for (const [examType, files] of Object.entries(healthCheckFiles)) {
                if (files && files.length > 0) {
                  for (const fileMeta of files) {
                    // 파일 객체가 있으면 추가 (없으면 메타데이터만)
                    if (fileMeta.file) {
                      healthCheckFormData.append('health_check_files', fileMeta.file)
                      healthCheckFormData.append('health_check_exam_types', examType)
                    } else {
                      // 파일이 이미 서버에 업로드되어 있으면 메타데이터만 전달
                      healthCheckFormData.append('health_check_files_meta', JSON.stringify(fileMeta))
                      healthCheckFormData.append('health_check_exam_types', examType)
                    }
                  }
                }
              }
              
              // 문진 데이터 추가
              for (const [key, value] of Object.entries(formData)) {
                if (value !== null && value !== undefined) {
                  if (typeof value === 'object' && !(value instanceof File)) {
                    healthCheckFormData.append(key, JSON.stringify(value))
                  } else {
                    healthCheckFormData.append(key, value)
                  }
                }
              }
              
              console.log("📤 건강검진 파일 포함하여 FormData로 AI 진단 요청")
              chatResponse = await axios.post("/chat", healthCheckFormData, {
                headers: {
                  ...headers,
                  'Content-Type': 'multipart/form-data'
                },
                timeout: 900000 // 15분 타임아웃 (여러 파일 처리에 충분한 시간 확보)
              })
            } else {
              // JSON으로 전송
              console.log("📤 JSON 데이터로 AI 진단 요청")
              chatResponse = await axios.post("/chat", formData, { headers })
            }
            
            // AI 응답 결과 저장
            sessionStorage.setItem('aiReply', chatResponse.data.reply)
            sessionStorage.setItem('cancerType', chatResponse.data.cancer || '')
            sessionStorage.setItem('cancerInfo', JSON.stringify(chatResponse.data.cancer_info || []))
            sessionStorage.setItem('isFallback', (chatResponse.data.fallback || false).toString())
            sessionStorage.setItem('treatmentList', JSON.stringify(chatResponse.data.treatment_list || []))
            sessionStorage.setItem('hospitalList', JSON.stringify(chatResponse.data.hospital_list || []))
            sessionStorage.setItem('diagnosedDisease', chatResponse.data.diagnosed_disease || '')
            
            if (chatResponse.data.liver_treatment_info) {
              sessionStorage.setItem('liverTreatmentInfo', JSON.stringify(chatResponse.data.liver_treatment_info))
            }
            
            // 건강검진 데이터 저장
            if (pendingHealthCheckData) {
              sessionStorage.setItem('healthCheckData', pendingHealthCheckData)
            }
            if (chatResponse.data.health_check_ai_analysis) {
              sessionStorage.setItem('healthCheckAiAnalysis', JSON.stringify(chatResponse.data.health_check_ai_analysis))
            }
            if (chatResponse.data.health_check_results) {
              sessionStorage.setItem('healthCheckResults', JSON.stringify(chatResponse.data.health_check_results))
            }
            
            // 의료영상 데이터 저장
            if (pendingMedicalImageData) {
              sessionStorage.setItem('medicalImageData', pendingMedicalImageData)
            }
            if (pendingMedicalImageFiles) {
              sessionStorage.setItem('medicalImageFiles', pendingMedicalImageFiles)
            }
            
            // 문진 데이터 저장
            sessionStorage.setItem('mainSymptom', formData.main_symptom)
            sessionStorage.setItem('bodyArea', pendingBodyArea || '')
            sessionStorage.setItem('bodyPart', pendingBodyPart || '')
            sessionStorage.setItem('userName', formData.name)
            sessionStorage.setItem('userBirthdate', formData.birthdate)
            sessionStorage.setItem('userAge', formData.age?.toString() || '')
            sessionStorage.setItem('userGender', formData.gender)
            sessionStorage.setItem('userPhone', formData.phone || '')
            sessionStorage.setItem('userAddress', formData.address || '')
            sessionStorage.setItem('startedWhen', formData.started_when || '')
            sessionStorage.setItem('progression', formData.progression || '')
            sessionStorage.setItem('additionalSymptoms', formData.additional_symptoms || '')
            sessionStorage.setItem('history', formData.history || '')
            sessionStorage.setItem('exposure', formData.exposure || '')
            sessionStorage.setItem('etc', formData.etc || '')
            
            // 저장된 문진 데이터 정리
            sessionStorage.removeItem('pendingFormData')
            sessionStorage.removeItem('pendingBodyArea')
            sessionStorage.removeItem('pendingBodyPart')
            sessionStorage.removeItem('pendingHealthCheckData')
            sessionStorage.removeItem('pendingHealthCheckFiles')
            sessionStorage.removeItem('pendingMedicalImageFiles')
            sessionStorage.removeItem('pendingMedicalImageData')
            
            console.log('✅ 문진 제출 완료, 결과 페이지로 즉시 이동')
            
            // 결과 페이지로 즉시 이동 (사용자가 이 페이지를 볼 시간 없이)
            router.replace('/result')
          } catch (submitError) {
            console.error('❌ 문진 제출 실패:', submitError)
            console.error('❌ 오류 상세:', {
              message: submitError.message,
              response: submitError.response?.data,
              status: submitError.response?.status
            })
            
            // 오류 메시지 생성 (boolean 값 처리)
            let errorMsg = '문진 제출 중 오류가 발생했습니다.'
            
            if (submitError.response?.data?.error) {
              const errorData = submitError.response.data.error
              if (typeof errorData === 'string') {
                errorMsg = errorData
              } else if (typeof errorData === 'object') {
                errorMsg = JSON.stringify(errorData)
              }
            } else if (submitError.response?.data?.message) {
              const messageData = submitError.response.data.message
              if (typeof messageData === 'string') {
                errorMsg = messageData
              } else if (typeof messageData === 'object') {
                errorMsg = JSON.stringify(messageData)
              }
            } else if (submitError.message) {
              errorMsg = submitError.message
            }
            
            // 에러 정보를 쿼리 파라미터로 전달하여 결과 페이지에서 표시
            router.replace(`/result?submit_error=${encodeURIComponent(errorMsg)}`)
          }
        } else {
          // 문진 데이터가 없으면 FormPage로 이동
          console.warn('⚠️ 결제 완료했지만 문진 데이터가 없습니다. 문진 페이지로 이동합니다.')
          router.replace('/form')
        }
      } else {
        throw new Error(response.data.error || '결제 승인 실패')
      }
    } else {
      // 결제 실패
      console.error('❌ 결제 실패:', resultMsg || '결제가 실패했습니다.')
      router.replace('/payment/error')
    }
  } catch (error) {
    console.error('결제 콜백 오류:', error)
    const errorMsg = error.response?.data?.error || error.message || '결제 처리 중 오류가 발생했습니다.'
    router.replace(`/payment/error?reason=${encodeURIComponent(errorMsg)}`)
  } finally {
    processing.value = false
  }
})

// 이 함수들은 더 이상 사용되지 않음 (페이지가 숨겨져 있으므로)
</script>

<style scoped>
/* 페이지를 완전히 숨김 */
.payment-callback {
  display: none !important;
  visibility: hidden;
  position: absolute;
  top: -9999px;
  left: -9999px;
}
</style>






