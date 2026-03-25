<template>
  <div class="home-container">
    <!-- 背景效果 -->
    <div class="background">
      <div class="digital-rain" v-for="i in 20" :key="i"></div>
      <div class="chains" v-for="i in 10" :key="'chain'+i"></div>
    </div>
    
    <!-- 内容区域 -->
    <div class="content">
      <h1 class="title">DES加密解密系统</h1>
      <p class="subtitle">使用国际标准DES算法保护您的文件安全</p>
      
      <div class="options">
        <router-link to="/encrypt" class="option-button encrypt-button">
          <div class="button-content">
            <div class="lock-icon">🔒</div>
            <span>加密文件</span>
          </div>
        </router-link>
        
        <router-link to="/decrypt" class="option-button decrypt-button">
          <div class="button-content">
            <div class="unlock-icon">🔓</div>
            <span>解密文件</span>
          </div>
        </router-link>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'HomeView'
}
</script>

<style scoped>
.home-container {
  position: relative;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
  display: flex;
  justify-content: center;
  align-items: center;
  font-family: 'Arial', sans-serif;
}

.background {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #0a0a23 0%, #1a1a40 50%, #0a0a23 100%);
  z-index: 0;
}

.digital-rain {
  position: absolute;
  top: 0;
  color: rgba(0, 255, 100, 0.3);
  font-family: monospace;
  font-size: 14px;
  white-space: nowrap;
  animation: rain linear infinite;
}

.chains {
  position: absolute;
  top: 0;
  width: 2px;
  height: 100%;
  background: linear-gradient(to bottom, transparent, rgba(100, 100, 255, 0.3), transparent);
  animation: chain-move linear infinite;
}

@keyframes rain {
  0% {
    transform: translateY(-100%);
  }
  100% {
    transform: translateY(100vh);
  }
}

@keyframes chain-move {
  0% {
    transform: translateX(0) rotate(0deg);
  }
  50% {
    transform: translateX(50px) rotate(5deg);
  }
  100% {
    transform: translateX(0) rotate(0deg);
  }
}

.content {
  position: relative;
  z-index: 1;
  text-align: center;
  color: white;
  padding: 40px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.title {
  font-size: 3rem;
  margin-bottom: 20px;
  text-shadow: 0 0 20px rgba(0, 255, 100, 0.5);
  animation: glow 2s ease-in-out infinite alternate;
}

.subtitle {
  font-size: 1.2rem;
  margin-bottom: 40px;
  color: rgba(255, 255, 255, 0.8);
}

.options {
  display: flex;
  gap: 40px;
  justify-content: center;
  margin-top: 40px;
}

.option-button {
  text-decoration: none;
  padding: 30px 50px;
  border-radius: 15px;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.encrypt-button {
  background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
  box-shadow: 0 0 20px rgba(0, 150, 255, 0.5);
  border: 2px solid rgba(0, 150, 255, 0.5);
}

.decrypt-button {
  background: linear-gradient(135deg, #27ae60 0%, #2ecc71 100%);
  box-shadow: 0 0 20px rgba(0, 255, 100, 0.5);
  border: 2px solid rgba(0, 255, 100, 0.5);
}

.option-button:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 30px rgba(0, 255, 100, 0.7);
}

.button-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
}

.lock-icon, .unlock-icon {
  font-size: 3rem;
  animation: pulse 2s ease-in-out infinite;
}

.option-button span {
  font-size: 1.5rem;
  font-weight: bold;
  color: white;
}

@keyframes glow {
  from {
    text-shadow: 0 0 20px rgba(0, 255, 100, 0.5);
  }
  to {
    text-shadow: 0 0 40px rgba(0, 255, 100, 0.8), 0 0 60px rgba(0, 255, 100, 0.6);
  }
}

@keyframes pulse {
  0% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.1);
  }
  100% {
    transform: scale(1);
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .options {
    flex-direction: column;
    align-items: center;
  }
  
  .title {
    font-size: 2rem;
  }
  
  .option-button {
    padding: 20px 40px;
  }
}
</style>
