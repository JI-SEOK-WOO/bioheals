<template>
  <section class="hero">
    <div class="overlay">
      <h1 class="headline">🧬 빠르고 정확한 AI 증상 분석</h1>
      <p class="subtext">바이오힐스는 당신의 증상을 분석하여
        신속하게 의료 방향을 제시합니다.</p>
      <router-link to="/form" class="cta-button">지금 진단받기</router-link>
    </div>
  </section>
</template>

<script setup>
import heroImage from '@/assets/images/home-hero-ai.webp'
</script>

<style scoped>
.hero {
  position: relative;
  background-image: url('@/assets/images/home-hero-ai.webp');
  background-size: cover;
  background-position: center;
  height: 85vh;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.overlay {
  background: rgba(0, 0, 0, 0.55);
  padding: 40px;
  border-radius: 12px;
  text-align: center;
  max-width: 700px;
}

.headline {
  font-size: 2.5rem;
  font-weight: bold;
  margin-bottom: 20px;
}

.subtext {
  font-size: 1.2rem;
  margin-bottom: 30px;
  color: #e0e0e0;
}

.cta-button {
  background-color: #4caf50;
  color: white;
  padding: 12px 28px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 6px;
  text-decoration: none;
  transition: background 0.3s;
}

.cta-button:hover {
  background-color: #43a047;
}
</style>
