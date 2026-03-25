<template>
  <div class="decrypt-container">
    <!-- 背景效果 -->
    <div class="background">
      <div class="digital-rain" v-for="i in 15" :key="i"></div>
      <div class="decrypted-pattern" v-for="i in 8" :key="'pattern'+i"></div>
    </div>
    
    <!-- 内容区域 -->
    <div class="content">
      <!-- 返回按钮 -->
      <router-link to="/" class="back-button">
        ← 返回主页
      </router-link>
      
      <h1 class="title">文件解密</h1>
      
      <!-- 密钥输入区域 -->
      <div class="key-section">
        <label for="decryption-key">解密密钥 (8字节):</label>
        <div class="key-input-container">
          <input 
            type="text" 
            id="decryption-key" 
            v-model="decryptionKey"
            maxlength="8"
            @input="validateKey"
            class="key-input"
            placeholder="请输入8字节密钥"
          >
        </div>
        <p v-if="keyError" class="error-message">{{ keyError }}</p>
      </div>
      
      <!-- 主要内容区域 -->
      <div class="main-content">
        <!-- 左侧：输入区域 -->
        <div class="input-section">
          <h2>输入待解密内容</h2>
          <textarea 
            v-model="inputText"
            class="content-textarea"
            placeholder="请输入需要解密的内容..."
          ></textarea>
          
          <div class="file-upload-section">
            <label class="file-upload-label">
              上传文件
              <input 
                type="file" 
                @change="handleFileUpload"
                accept=".txt"
                class="file-upload-input"
              >
            </label>
            <p class="file-type-hint">支持的文件类型: .txt</p>
            <p v-if="selectedFile" class="selected-file">已选择: {{ selectedFile.name }}</p>
          </div>
          
          <button @click="decryptContent" class="action-button decrypt-button">
            解密
          </button>
        </div>
        
        <!-- 右侧：输出区域 -->
        <div class="output-section">
          <h2>解密结果</h2>
          <textarea 
            v-model="outputText"
            class="content-textarea"
            readonly
            placeholder="解密结果将显示在这里..."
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
  name: 'DecryptView',
  data() {
    return {
      decryptionKey: '',
      inputText: '',
      outputText: '',
      keyError: '',
      selectedFile: null
    }
  },
  methods: {
    validateKey() {
      if (this.decryptionKey.length > 8) {
        this.keyError = '密钥长度不能超过8字节';
      } else if (this.decryptionKey.length < 8 && this.decryptionKey.length > 0) {
        this.keyError = '密钥长度必须为8字节';
      } else {
        this.keyError = '';
      }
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
    async decryptContent() {
      if (this.decryptionKey.length !== 8) {
        this.keyError = '请输入8字节密钥';
        return;
      }
      
      try {
        // 调用Python后端API进行解密
        const response = await fetch('http://localhost:8081/decrypt', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            key: this.decryptionKey,
            text: this.inputText
          })
        });
        
        const data = await response.json();
        if (data.error) {
          this.outputText = '解密失败: ' + data.error;
        } else {
          this.outputText = data.data || '';
        }
      } catch (error) {
        console.error('解密失败:', error);
        this.outputText = '解密失败: 后端服务未运行';
        // 尝试使用前端DES算法作为备份
        try {
          // 将Base64编码的密文转换回原始密文
          const encrypted = decodeURIComponent(escape(atob(this.inputText)));
          const des = new DES(this.decryptionKey);
          const decrypted = des.decrypt(encrypted);
          this.outputText = decrypted;
        } catch (e) {
          this.outputText = '解密失败: ' + e.message;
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
      a.download = 'decrypted.txt';
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    }
  }
}
</script>

<style scoped>
.decrypt-container {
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
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #2a4365 100%);
  z-index: 0;
}

.digital-rain {
  position: absolute;
  top: 0;
  color: rgba(100, 200, 255, 0.2);
  font-family: monospace;
  font-size: 12px;
  white-space: nowrap;
  animation: rain linear infinite;
}

.decrypted-pattern {
  position: absolute;
  width: 100px;
  height: 100px;
  border: 1px solid rgba(100, 200, 255, 0.3);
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
    transform: translate(-20px, 20px) rotate(-180deg);
  }
  100% {
    transform: translate(0, 0) rotate(-360deg);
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
  text-shadow: 0 0 20px rgba(100, 200, 255, 0.5);
  animation: glow 2s ease-in-out infinite alternate;
}

.key-section {
  margin-bottom: 30px;
  padding: 20px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(100, 200, 255, 0.2);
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
  border: 2px solid rgba(100, 200, 255, 0.3);
  border-radius: 5px;
  background: rgba(0, 0, 0, 0.3);
  color: white;
  font-size: 16px;
}

.key-input:focus {
  outline: none;
  border-color: rgba(100, 200, 255, 0.8);
  box-shadow: 0 0 10px rgba(100, 200, 255, 0.5);
}

.error-message {
  color: #ff4757;
  margin-top: 5px;
  font-size: 14px;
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
  text-shadow: 0 0 10px rgba(100, 200, 255, 0.3);
}

.content-textarea {
  flex: 1;
  padding: 20px;
  border: 2px solid rgba(100, 200, 255, 0.3);
  border-radius: 10px;
  background: rgba(0, 0, 0, 0.3);
  color: white;
  font-size: 16px;
  resize: none;
  font-family: 'Courier New', monospace;
}

.content-textarea:focus {
  outline: none;
  border-color: rgba(100, 200, 255, 0.8);
  box-shadow: 0 0 10px rgba(100, 200, 255, 0.5);
}

.file-upload-section {
  margin: 15px 0;
}

.file-upload-label {
  display: inline-block;
  padding: 10px 20px;
  border: 2px solid rgba(100, 200, 255, 0.3);
  border-radius: 5px;
  background: rgba(0, 0, 0, 0.3);
  color: white;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-bottom: 10px;
}

.file-upload-label:hover {
  background: rgba(100, 200, 255, 0.2);
  border-color: rgba(100, 200, 255, 0.8);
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
  color: rgba(100, 200, 255, 0.8);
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

.decrypt-button {
  background: linear-gradient(135deg, #16213e 0%, #2a4365 100%);
  box-shadow: 0 0 15px rgba(100, 200, 255, 0.3);
}

.decrypt-button:hover {
  background: linear-gradient(135deg, #2a4365 0%, #16213e 100%);
  transform: translateY(-2px);
  box-shadow: 0 0 20px rgba(100, 200, 255, 0.5);
}

.output-actions {
  display: flex;
  gap: 10px;
  margin-top: 15px;
}

.copy-button {
  flex: 1;
  background: rgba(100, 200, 255, 0.2);
}

.copy-button:hover {
  background: rgba(100, 200, 255, 0.3);
}

.download-button {
  flex: 1;
  background: linear-gradient(135deg, #16213e 0%, #2a4365 100%);
}

.download-button:hover {
  background: linear-gradient(135deg, #2a4365 0%, #16213e 100%);
  transform: translateY(-2px);
}

@keyframes glow {
  from {
    text-shadow: 0 0 20px rgba(100, 200, 255, 0.5);
  }
  to {
    text-shadow: 0 0 40px rgba(100, 200, 255, 0.8), 0 0 60px rgba(100, 200, 255, 0.6);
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