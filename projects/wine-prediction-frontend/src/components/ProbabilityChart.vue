<template>
  <div class="chart" role="img" aria-label="各类别概率条形图">
    <div v-for="item in entries" :key="item.label" class="row">
      <span class="label">{{ item.label }}</span>
      <div class="bar-track">
        <div
          class="bar-fill"
          :class="{ top: item.value === maxValue }"
          :style="{ width: `${Math.round(item.value * 100)}%` }"
        />
      </div>
      <span class="value">{{ (item.value * 100).toFixed(1) }}%</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  probabilities: Record<string, number>
}>()

const entries = computed(() =>
  Object.entries(props.probabilities).map(([label, value]) => ({ label, value })),
)
const maxValue = computed(() => Math.max(...entries.value.map((e) => e.value), 0))
</script>

<style scoped>
.chart {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.row {
  display: grid;
  grid-template-columns: 72px 1fr 58px;
  align-items: center;
  gap: 10px;
  font-size: 14px;
}
.bar-track {
  height: 18px;
  background: #eef1f6;
  border-radius: 9px;
  overflow: hidden;
}
.bar-fill {
  height: 100%;
  background: #7c8cf8;
  border-radius: 9px;
  transition: width 0.4s ease;
}
.bar-fill.top {
  background: #5b5bd6;
}
.value {
  text-align: right;
  font-variant-numeric: tabular-nums;
  color: #334155;
}
</style>
