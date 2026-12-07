<template>
  <section class="card">
    <h2>预测历史</h2>
    <p class="hint">
      来自后端 <code>GET /history</code>，最近 20 条。每次预测成功后都会记入 SQLite。
    </p>

    <!-- 加载态 -->
    <div v-if="store.historyStatus === 'loading'" class="state">
      <span class="spinner" aria-hidden="true" /> 正在加载历史记录……
    </div>

    <!-- 错误态 -->
    <div v-else-if="store.historyStatus === 'error'" class="state error-box">
      <p>历史记录加载失败：{{ store.historyError }}</p>
      <button type="button" @click="store.loadHistory()">重新加载</button>
    </div>

    <!-- 空态：后端正常但一条记录都没有，不是出错 -->
    <div v-else-if="store.historyEmpty" class="state empty-box">
      <p>还没有预测记录。</p>
      <p class="hint">在上面提交一次预测，记录就会出现在这里。</p>
    </div>

    <!-- 正常列表 -->
    <ol v-else class="history-list">
      <li v-for="item in store.history" :key="item.id" class="history-item">
        <div class="history-head">
          <strong>预测为 {{ classLabel(item.predicted_class) }}</strong>
          <span class="time">{{ formatTime(item.created_at) }}</span>
        </div>
        <ProbabilityChart :probabilities="item.probabilities" />
      </li>
    </ol>
  </section>
</template>

<script setup lang="ts">
import { usePredictionStore } from '../stores/prediction'
import ProbabilityChart from './ProbabilityChart.vue'

const store = usePredictionStore()

function classLabel(n: number): string {
  return `class_${n}`
}

function formatTime(iso: string): string {
  const d = new Date(iso)
  return Number.isNaN(d.getTime()) ? iso : d.toLocaleString('zh-CN')
}
</script>

<style scoped>
.history-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.history-item {
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 12px;
}
.history-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 10px;
  font-size: 14px;
}
.time {
  color: #64748b;
  font-size: 13px;
}
</style>
