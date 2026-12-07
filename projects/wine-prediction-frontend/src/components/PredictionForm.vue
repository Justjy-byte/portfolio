<template>
  <section class="card">
    <h2>输入 13 个化学特征</h2>
    <p class="hint">
      默认值取自 wine_data.csv 的第 1 行真实样本（类别 class_0），可直接提交试一次；
      也可以改任意数值再预测。随机森林不做标准化，输入的就是原始数值。
    </p>
    <form @submit.prevent="store.submitPrediction()">
      <div class="grid">
        <label v-for="f in FEATURES" :key="f.key" class="field">
          <span>{{ f.label }} <small>({{ f.key }}{{ f.unit ? ` · ${f.unit}` : '' }})</small></span>
          <input
            type="number"
            :min="f.min"
            :max="f.max"
            :step="f.step"
            :value="store.features[f.key]"
            :disabled="store.status === 'loading'"
            @input="onInput(f.key, $event)"
          />
        </label>
      </div>
      <div class="actions">
        <button type="submit" :disabled="store.status === 'loading'">
          {{ store.status === 'loading' ? '预测中……' : '提交预测' }}
        </button>
        <button type="button" class="ghost" @click="store.resetForm()">恢复默认值</button>
      </div>
    </form>

    <!-- 加载态：按钮已禁用并显示“预测中”，页面其余部分可继续看 -->
    <div v-if="store.status === 'loading'" class="state">
      <span class="spinner" aria-hidden="true" /> 正在请求后端预测……
    </div>

    <!-- 错误态：说清原因，并给演示模式的出口 -->
    <div v-if="store.status === 'error'" class="state error-box" role="alert">
      <p>预测失败：{{ store.error }}</p>
      <p class="hint">
        后端没启动时最常见。先启动 wine-backend（见 README），或点下面进入演示模式。
      </p>
      <button type="button" @click="store.useDemoMode()">进入演示模式（示例数据）</button>
    </div>

    <!-- 成功态 -->
    <div v-if="store.status === 'success' && store.result" class="result">
      <h3>
        预测结果：{{ store.result.class_name }}
        <span v-if="store.mode === 'mock'" class="mock-tag">演示数据，非真实预测</span>
      </h3>
      <ProbabilityChart :probabilities="store.result.probabilities" />
      <p class="hint">
        概率由随机森林的 predict_proba 给出，三类之和为 1。离线测试集准确率 96%
        是原分类项目的评估结果，不是本次接口预测的准确率。
      </p>
    </div>
  </section>
</template>

<script setup lang="ts">
import { FEATURES } from '../data/features'
import { usePredictionStore } from '../stores/prediction'
import ProbabilityChart from './ProbabilityChart.vue'

const store = usePredictionStore()

function onInput(key: string, event: Event): void {
  const el = event.target as HTMLInputElement
  const value = Number(el.value)
  if (!Number.isNaN(value)) store.features[key] = value
}
</script>

<style scoped>
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(210px, 1fr));
  gap: 12px;
  margin: 12px 0;
}
.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 14px;
}
.field small {
  color: #64748b;
}
.field input {
  padding: 8px 10px;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  font-size: 15px;
}
.actions {
  display: flex;
  gap: 10px;
  margin-top: 4px;
}
.result {
  margin-top: 18px;
  border-top: 1px solid #e2e8f0;
  padding-top: 14px;
}
.mock-tag {
  font-size: 12px;
  color: #b45309;
  background: #fef3c7;
  border-radius: 6px;
  padding: 2px 8px;
  margin-left: 8px;
  vertical-align: middle;
}
</style>
