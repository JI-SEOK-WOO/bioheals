<template>
  <div class="home-container text-center py-20 px-6">
    <!-- Hero Section -->
    <section class="hero-section mb-20">
      <h1 class="hero-title">오진 없는 세상,</h1>
      <h2 class="hero-subtitle">바이오힐스가 만듭니다</h2>
      <p class="hero-description">
        AI 기반 증상 분석, 치료 가이드, 오진 사례 라이브러리를 한 곳에.
      </p>
      <router-link
        to="/form"
        class="primary-button"
      >
        AI 문진 시작하기
      </router-link>
    </section>
    
    <!-- 서비스 카드 Section -->
    <section class="services grid md:grid-cols-3 gap-8 mb-20">
      <div class="service-card">
        <h3 class="card-title">AI 증상 진단</h3>
        <p class="card-description">심층 문진을 통해 주요 질병을 빠르게 예측합니다.</p>
      </div>
      <div class="service-card">
        <h3 class="card-title">치료 가이드</h3>
        <p class="card-description">간, 위, 폐 등 질환별 치료법을 효과/비용 중심으로 비교합니다.</p>
      </div>
      <div class="service-card">
        <h3 class="card-title">오진 사례 라이브러리</h3>
        <p class="card-description">실제 뉴스 기반 오진 사례를 검색하고 확인할 수 있습니다.</p>
      </div>
    </section>

    <!-- 프리미엄 배너 -->
    <section class="premium-banner max-w-3xl mx-auto">
      <h3 class="premium-title">정밀 진단이 필요하신가요?</h3>
      <p class="premium-description">
        월 9,900원으로 프리미엄 서비스를 이용해 보세요.
      </p>
      <router-link
        to="/subscription"
        class="secondary-button"
      >
        프리미엄 가입하기
      </router-link>
    </section>
  </div>
</template>

<script setup>
import HeroSection from '@/components/HeroSection.vue'
</script>

<style scoped>
/* 골드 테마 CSS 변수 */
:root {
  --gold-primary: #D4AF37;
  --gold-dark: #B8860B;
  --gold-light: #F5DEB3;
  --gold-accent: #FFD700;
  --bronze: #CD7F32;
  --cream: #FFFEF0;
  --text-dark: #1a1a1a;
}

.hero {
  position: relative;
  background-image: url('@/assets/images/home-hero-ai.webp');
  background-size: cover;
  background-position: center;
  height: 90vh;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
}

.overlay {
  background-color: rgba(0, 0, 0, 0.5);
  padding: 40px;
  border-radius: 10px;
  text-align: center;
}

.cta-button {
  display: inline-block;
  margin-top: 20px;
  padding: 12px 24px;
  background: linear-gradient(135deg, #D4AF37 0%, #FFD700 100%);
  color: #1a1a1a;
  font-weight: bold;
  border-radius: 6px;
  text-decoration: none;
}

/* 전체 배경 - 골드 테마 */
.home-container {
  background: linear-gradient(to bottom, #FFFEF0, #FFF8E7);
  min-height: 100vh;
}

/* Hero 영역 - 골드 테마 */
.hero-section {
  margin-bottom: 80px;
  padding: 60px 20px;
  background: linear-gradient(135deg, #FFFEF0 0%, #FFF8E7 100%);
  border-radius: 30px;
  box-shadow: 0 10px 40px rgba(212, 175, 55, 0.2);
}

.hero-title {
  font-size: 3rem;
  font-weight: 800;
  background: linear-gradient(135deg, #B8860B 0%, #FFD700 50%, #B8860B 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 10px;
  text-shadow: 0 2px 4px rgba(212, 175, 55, 0.2);
}

.hero-subtitle {
  font-size: 2.5rem;
  color: #2C1810;
  font-weight: 700;
  margin-bottom: 20px;
}

.hero-description {
  font-size: 1.25rem;
  color: #5C4033;
  margin-bottom: 40px;
  font-weight: 500;
}

/* 주요 버튼 - 골드 그라데이션 */
.primary-button {
  display: inline-block;
  background: linear-gradient(135deg, #D4AF37 0%, #FFD700 100%);
  color: #1a1a1a;
  font-size: 1.25rem;
  padding: 16px 40px;
  border-radius: 15px;
  font-weight: 700;
  transition: all 0.3s ease;
  box-shadow: 0 6px 20px rgba(212, 175, 55, 0.4);
  text-decoration: none;
  text-shadow: 0 1px 2px rgba(255, 255, 255, 0.5);
}

.primary-button:hover {
  background: linear-gradient(135deg, #FFD700 0%, #D4AF37 100%);
  transform: translateY(-3px);
  box-shadow: 0 10px 30px rgba(212, 175, 55, 0.6);
}

/* 서비스 카드 영역 - 골드 테마 */
.services {
  padding: 0 20px;
  max-width: 1400px;
  margin: 0 auto 100px;
  gap: 30px;
}

.service-card {
  background: linear-gradient(135deg, #FFFFFF 0%, #FFFEF0 100%);
  border: 2px solid rgba(212, 175, 55, 0.3);
  border-radius: 20px;
  padding: 40px 30px;
  box-shadow: 0 8px 25px rgba(212, 175, 55, 0.15);
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.service-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 5px;
  background: linear-gradient(90deg, #D4AF37 0%, #FFD700 50%, #D4AF37 100%);
}

.service-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 15px 40px rgba(212, 175, 55, 0.3);
  border-color: #D4AF37;
  background: linear-gradient(135deg, #FFFEF0 0%, #FFF8E7 100%);
}

.card-title {
  font-size: 1.75rem;
  font-weight: 800;
  margin-bottom: 16px;
  background: linear-gradient(135deg, #B8860B 0%, #FFD700 50%, #B8860B 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.card-description {
  font-size: 1.1rem;
  color: #5C4033;
  line-height: 1.7;
}

/* 프리미엄 배너 - 골드 테마 */
.premium-banner {
  background: linear-gradient(135deg, #FFD700 0%, #D4AF37 100%);
  border: 3px solid #B8860B;
  padding: 50px 40px;
  border-radius: 25px;
  text-align: center;
  box-shadow:
    0 10px 40px rgba(212, 175, 55, 0.4),
    inset 0 2px 4px rgba(255, 255, 255, 0.3);
  max-width: 1200px;
  margin: 0 auto;
}

.premium-title {
  font-size: 2.25rem;
  font-weight: 800;
  color: #1a1a1a;
  margin-bottom: 16px;
  text-shadow: 0 2px 4px rgba(255, 255, 255, 0.5);
}

.premium-description {
  font-size: 1.2rem;
  color: #2C1810;
  margin-bottom: 30px;
  font-weight: 600;
}

/* 프리미엄 가입 버튼 - 반전 골드 */
.secondary-button {
  display: inline-block;
  background: linear-gradient(135deg, #FFFFFF 0%, #FFFEF0 100%);
  color: #1a1a1a;
  font-size: 1.2rem;
  padding: 16px 40px;
  border-radius: 15px;
  font-weight: 700;
  transition: all 0.3s ease;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.2);
  text-decoration: none;
  border: 2px solid #B8860B;
}

.secondary-button:hover {
  background: linear-gradient(135deg, #FFFEF0 0%, #FFFFFF 100%);
  transform: translateY(-3px);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
  border-color: #8B6914;
}

/* PC 화면 - 넓게 */
@media (min-width: 1024px) {
  .home-container {
    max-width: 1600px;
    margin: 0 auto;
    padding: 40px 60px;
  }

  .hero-section {
    padding: 80px 60px;
  }

  .hero-title {
    font-size: 3.5rem;
  }

  .hero-subtitle {
    font-size: 2.75rem;
  }

  .services {
    grid-template-columns: repeat(3, 1fr);
    gap: 40px;
  }
}

/* 태블릿 */
@media (min-width: 768px) and (max-width: 1023px) {
  .home-container {
    padding: 30px 40px;
  }

  .services {
    grid-template-columns: repeat(2, 1fr);
    gap: 25px;
  }

  .hero-title {
    font-size: 2.5rem;
  }

  .hero-subtitle {
    font-size: 2rem;
  }
}

/* 모바일 */
@media (max-width: 767px) {
  .home-container {
    padding: 20px 15px;
  }

  .hero-section {
    padding: 40px 20px;
    margin-bottom: 40px;
  }

  .hero-title {
    font-size: 2rem;
  }

  .hero-subtitle {
    font-size: 1.5rem;
  }

  .hero-description {
    font-size: 1rem;
  }

  .primary-button {
    font-size: 1rem;
    padding: 12px 28px;
  }

  .services {
    grid-template-columns: 1fr;
    gap: 20px;
    margin-bottom: 50px;
  }

  .service-card {
    padding: 30px 20px;
  }

  .card-title {
    font-size: 1.4rem;
  }

  .card-description {
    font-size: 0.95rem;
  }

  .premium-banner {
    padding: 35px 25px;
  }

  .premium-title {
    font-size: 1.75rem;
  }

  .premium-description {
    font-size: 1rem;
  }

  .secondary-button {
    font-size: 1rem;
    padding: 12px 30px;
  }
}
</style>
