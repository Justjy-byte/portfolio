<template>
  <div class="page">
    <header class="hero">
      <h1>葡萄酒分类预测 · 前端</h1>
      <p>
        Vue 3 + TypeScript + Pinia 的前端层，接我自己的 Flask 预测服务
        <code>wine-backend</code>。本项目的重点是前后端联调：类型化 API
        客户端、Pinia 集中管理状态、加载 / 空 / 错误三种界面状态。
      </p>
    </header>

    <!-- 后端连接状态：页面一打开就检查，不等用户提交才发现后端没开 -->
    <div
      v-if="store.backendOk === false"
      class="banner error-box"
      role="alert"
    >
      <strong>连不上后端。</strong>
      {{ store.error || '请先启动 wine-backend 服务（见 README），再刷新本页。' }}
      <div class="banner-actions">
        <button type="button" @click="retryBackend()">重新检查后端</button>
        <button type="button" class="ghost" @click="store.useDemoMode()">
          进入演示模式（示例数据）
        </button>
      </div>
    </div>
    <div v-else-if="store.mode === 'mock'" class="banner mock-banner">
      <strong>演示模式：</strong>当前显示的是标注过的示例数据，不是真实模型预测。
      启动后端后可点「回到真实后端」。
      <button type="button" @click="store.backToLive()">回到真实后端</button>
    </div>
    <div v-else-if="store.backendOk === true" class="banner ok-banner">
      后端已连接：{{ store.backendModel || 'wine-backend' }} · 地址
      {{ apiBase }}
    </div>
    <div v-else class="banner">正在检查后端连接……</div>

    <main>
      <PredictionForm />
      <HistoryList />
    </main>

    <footer>
      <p>
        学校项目 · 未公网部署。后端只监听本地（127.0.0.1:5000），本前端无账号、无鉴权。
        预测结果的 96% 是原葡萄酒分类项目的离线测试集准确率，不是线上准确率。
      </p>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { API_BASE_URL } from './api/client'
import HistoryList from './components/HistoryList.vue'
import PredictionForm from './components/PredictionForm.vue'
import { usePredictionStore } from './stores/prediction'

const store = usePredictionStore()
const apiBase = API_BASE_URL

async function retryBackend(): Promise<void> {
  await store.checkBackend()
  if (store.backendOk) void store.loadHistory()
}

onMounted(() => {
  void store.checkBackend().then(() => {
    if (store.backendOk) void store.loadHistory()
  })
})
</script>

<style scoped>
.page {
  max-width: 920px;
  margin: 0 auto;
  padding: 24px 16px 40px;
  font-family: system-ui, -apple-system, 'PingFang SC', 'Microsoft YaHei', sans-serif;
  color: #1e293b;
}
.hero h1 {
  font-size: 26px;
  margin: 0 0 8px;
}
.hero p {
  color: #475569;
  line-height: 1.7;
}
.banner {
  border-radius: 10px;
  padding: 12px 14px;
  margin: 16px 0;
  background: #f1f5f9;
  font-size: 14px;
  line-height: 1.6;
}
.banner-actions {
  display: flex;
  gap: 10px;
  margin-top: 10px;
}
.ok-banner {
  background: #ecfdf5;
  color: #065f46;
}
.mock-banner {
  background: #fffbeb;
  color: #92400e;
}
.mock-banner button {
  margin-left: 8px;
}
main {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
footer {
  margin-top: 24px;
  color: #64748b;
  font-size: 13px;
  line-height: 1.7;
}
</style>
