<template>
  <div class="encrypt-container">
    <!-- 背景效果 -->
    <div class="background">
      <div class="digital-rain" v-for="i in 15" :key="i"></div>
      <div class="encrypted-pattern" v-for="i in 8" :key="'pattern'+i"></div>
    </div>
    
    <!-- 内容区域 -->
    <div class="content">
      <!-- 返回按钮 -->
      <router-link to="/" class="back-button">
        ← 返回主页
      </router-link>
      
      <h1 class="title">文件加密</h1>
      
      <!-- 密钥输入区域 -->
      <div class="key-section">
        <label for="encryption-key">加密密钥 (8字节):</label>
        <div class="key-input-container">
          <input 
            type="text" 
            id="encryption-key" 
            v-model="encryptionKey"
            maxlength="8"
            @input="validateKey"
            class="key-input"
            placeholder="请输入8字节密钥"
          >
          <button @click="generateKey" class="generate-key-button">
            生成密钥
          </button>
        </div>
        <p v-if="keyError" class="error-message">{{ keyError }}</p>
        <button @click="copyKey" class="copy-button">
          复制密钥
        </button>
      </div>
      
      <!-- 主要内容区域 -->
      <div class="main-content">
        <!-- 左侧：输入区域 -->
        <div class="input-section">
          <h2>输入待加密内容</h2>
          <textarea 
            v-model="inputText"
            class="content-textarea"
            placeholder="请输入需要加密的内容..."
          ></textarea>
          
          <div class="file-upload-section">
            <label class="file-upload-label">
              上传文件
              <input 
                type="file" 
                @change="handleFileUpload"
                accept=".txt,.doc,.docx"
                class="file-upload-input"
              >
            </label>
            <p class="file-type-hint">支持的文件类型: .txt, .doc, .docx</p>
            <p v-if="selectedFile" class="selected-file">已选择: {{ selectedFile.name }}</p>
          </div>
          
          <button @click="encryptContent" class="action-button encrypt-button">
            加密
          </button>
        </div>
        
        <!-- 右侧：输出区域 -->
        <div class="output-section">
          <h2>加密结果</h2>
          <textarea 
            v-model="outputText"
            class="content-textarea"
            readonly
            placeholder="加密结果将显示在这里..."
          ></textarea>
          
          <div class="output-actions">
            <button @click="copyOutput" class="action-button copy-button">
              复制结果
            </button>
            <button @click="downloadOutput" class="action-button download-button">
              导出为.txt
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import DES from '@/utils/des.js';

export default {
  name: 'EncryptView',
  data() {
    return {
      encryptionKey: '',
      inputText: '',
      outputText: '',
      keyError: '',
      selectedFile: null
    }
  },
  methods: {
    validateKey() {
      if (this.encryptionKey.length > 8) {
        this.keyError = '密钥长度不能超过8字节';
      } else if (this.encryptionKey.length < 8 && this.encryptionKey.length > 0) {
        this.keyError = '密钥长度必须为8字节';
      } else {
        this.keyError = '';
      }
    },
    generateKey() {
      const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
      let key = '';
      for (let i = 0; i < 8; i++) {
        key += chars.charAt(Math.floor(Math.random() * chars.length));
      }
      this.encryptionKey = key;
      this.keyError = '';
    },
    copyKey() {
      navigator.clipboard.writeText(this.encryptionKey)
        .then(() => {
          alert('密钥已复制到剪贴板');
        })
        .catch(err => {
          console.error('复制失败:', err);
        });
    },
    handleFileUpload(event) {
      const file = event.target.files[0];
      if (file) {
        this.selectedFile = file;
        const reader = new FileReader();
        reader.onload = (e) => {
          this.inputText = e.target.result;
        };
        reader.readAsText(file);
      }
    },
    async encryptContent() {
      if (this.encryptionKey.length !== 8) {
        this.keyError = '请输入8字节密钥';
        return;
      }
      
      try {
        // 调用Python后端API进行加密
        const response = await fetch('http://localhost:8081/encrypt', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            key: this.encryptionKey,
            text: this.inputText
          })
        });
        
        const data = await response.json();
        if (data.error) {
          this.outputText = '加密失败: ' + data.error;
        } else {
          // 使用后端返回的Base64编码结果
          this.outputText = data.data || '';
        }
      } catch (error) {
        console.error('加密失败:', error);
        this.outputText = '加密失败: 后端服务未运行';
        // 尝试使用前端DES算法作为备份
        try {
          const des = new DES(this.encryptionKey);
          const encrypted = des.encrypt(this.inputText);
          this.outputText = btoa(unescape(encodeURIComponent(encrypted)));
        } catch (e) {
          this.outputText = '加密失败: ' + e.message;
        }
      }
    },
    copyOutput() {
      navigator.clipboard.writeText(this.outputText)
        .then(() => {
          alert('结果已复制到剪贴板');
        })
        .catch(err => {
          console.error('复制失败:', err);
        });
    },
    downloadOutput() {
      if (!this.outputText) return;
      
      const blob = new Blob([this.outputText], { type: 'text/plain' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'encrypted.txt';
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    }
  }
}
</script>

<style scoped>
.encrypt-container {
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
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
  z-index: 0;
}

.digital-rain {
  position: absolute;
  top: 0;
  color: rgba(0, 255, 150, 0.2);
  font-family: monospace;
  font-size: 12px;
  white-space: nowrap;
  animation: rain linear infinite;
}

.encrypted-pattern {
  position: absolute;
  width: 100px;
  height: 100px;
  border: 1px solid rgba(0, 255, 150, 0.3);
  border-radius: 50%;
  animation: pattern-move linear infinite;
}

@keyframes rain {
  0% {
    transform: translateY(-100%);
  }
  100% {
    transform: translateY(100vh);
  }
}

@keyframes pattern-move {
  0% {
    transform: translate(0, 0) rotate(0deg);
  }
  50% {
    transform: translate(20px, 20px) rotate(180deg);
  }
  100% {
    transform: translate(0, 0) rotate(360deg);
  }
}

.content {
  position: relative;
  z-index: 1;
  width: 90%;
  max-width: 1200px;
  min-height: 80%;
  height: auto;
  padding: 30px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: white;
  display: flex;
  flex-direction: column;
}

.back-button {
  position: absolute;
  top: 20px;
  left: 20px;
  color: white;
  text-decoration: none;
  padding: 10px 15px;
  border-radius: 5px;
  background: rgba(255, 255, 255, 0.1);
  transition: all 0.3s ease;
}

.back-button:hover {
  background: rgba(255, 255, 255, 0.2);
  transform: translateX(-5px);
}

.title {
  text-align: center;
  font-size: 2.5rem;
  margin-bottom: 30px;
  text-shadow: 0 0 20px rgba(0, 255, 150, 0.5);
  animation: glow 2s ease-in-out infinite alternate;
}

.key-section {
  margin-bottom: 30px;
  padding: 20px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(0, 255, 150, 0.2);
}

.key-section label {
  display: block;
  margin-bottom: 10px;
  font-weight: bold;
  color: rgba(255, 255, 255, 0.9);
}

.key-input-container {
  display: flex;
  gap: 10px;
  margin-bottom: 10px;
}

.key-input {
  flex: 1;
  padding: 12px;
  border: 2px solid rgba(0, 255, 150, 0.3);
  border-radius: 5px;
  background: rgba(0, 0, 0, 0.3);
  color: white;
  font-size: 16px;
}

.key-input:focus {
  outline: none;
  border-color: rgba(0, 255, 150, 0.8);
  box-shadow: 0 0 10px rgba(0, 255, 150, 0.5);
}

.generate-key-button {
  padding: 12px 20px;
  border: none;
  border-radius: 5px;
  background: linear-gradient(135deg, #16213e 0%, #0f3460 100%);
  color: white;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s ease;
}

.generate-key-button:hover {
  background: linear-gradient(135deg, #0f3460 0%, #16213e 100%);
  transform: translateY(-2px);
}

.error-message {
  color: #ff4757;
  margin-top: 5px;
  font-size: 14px;
}

.copy-button {
  padding: 8px 15px;
  border: none;
  border-radius: 5px;
  background: rgba(0, 255, 150, 0.2);
  color: white;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 14px;
}

.copy-button:hover {
  background: rgba(0, 255, 150, 0.3);
}

.main-content {
  display: flex;
  gap: 30px;
  min-height: 400px;
  height: auto;
  flex: 1;
}

.input-section, .output-section {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.input-section h2, .output-section h2 {
  margin-bottom: 15px;
  color: rgba(255, 255, 255, 0.9);
  text-shadow: 0 0 10px rgba(0, 255, 150, 0.3);
}

.content-textarea {
  flex: 1;
  padding: 20px;
  border: 2px solid rgba(0, 255, 150, 0.3);
  border-radius: 10px;
  background: rgba(0, 0, 0, 0.3);
  color: white;
  font-size: 16px;
  resize: none;
  font-family: 'Courier New', monospace;
}

.content-textarea:focus {
  outline: none;
  border-color: rgba(0, 255, 150, 0.8);
  box-shadow: 0 0 10px rgba(0, 255, 150, 0.5);
}

.file-upload-section {
  margin: 15px 0;
}

.file-upload-label {
  display: inline-block;
  padding: 10px 20px;
  border: 2px solid rgba(0, 255, 150, 0.3);
  border-radius: 5px;
  background: rgba(0, 0, 0, 0.3);
  color: white;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-bottom: 10px;
}

.file-upload-label:hover {
  background: rgba(0, 255, 150, 0.2);
  border-color: rgba(0, 255, 150, 0.8);
}

.file-upload-input {
  display: none;
}

.file-type-hint {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.6);
  margin: 5px 0;
}

.selected-file {
  font-size: 14px;
  color: rgba(0, 255, 150, 0.8);
  margin: 5px 0;
}

.action-button {
  padding: 12px 20px;
  border: none;
  border-radius: 5px;
  color: white;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-top: 15px;
}

.encrypt-button {
  background: linear-gradient(135deg, #16213e 0%, #0f3460 100%);
  box-shadow: 0 0 15px rgba(0, 255, 150, 0.3);
}

.encrypt-button:hover {
  background: linear-gradient(135deg, #0f3460 0%, #16213e 100%);
  transform: translateY(-2px);
  box-shadow: 0 0 20px rgba(0, 255, 150, 0.5);
}

.output-actions {
  display: flex;
  gap: 10px;
  margin-top: 15px;
}

.copy-button {
  flex: 1;
  background: rgba(0, 255, 150, 0.2);
}

.copy-button:hover {
  background: rgba(0, 255, 150, 0.3);
}

.download-button {
  flex: 1;
  background: linear-gradient(135deg, #16213e 0%, #0f3460 100%);
}

.download-button:hover {
  background: linear-gradient(135deg, #0f3460 0%, #16213e 100%);
  transform: translateY(-2px);
}

@keyframes glow {
  from {
    text-shadow: 0 0 20px rgba(0, 255, 150, 0.5);
  }
  to {
    text-shadow: 0 0 40px rgba(0, 255, 150, 0.8), 0 0 60px rgba(0, 255, 150, 0.6);
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .main-content {
    flex-direction: column;
    height: auto;
  }
  
  .input-section, .output-section {
    margin-bottom: 20px;
  }
  
  .content-textarea {
    height: 200px;
  }
  
  .title {
    font-size: 2rem;
  }
}
</style>