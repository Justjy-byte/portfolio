<template>
  <!-- 体重折线图：手写 SVG，不引入图表库 -->
  <div v-if="points.length < 2" class="hint">至少需要 2 条体重记录才能画图。</div>
  <svg v-else viewBox="0 0 400 180" style="width: 100%; height: auto; display: block">
    <line x1="36" y1="10" x2="36" y2="150" stroke="#ddd" />
    <line x1="36" y1="150" x2="390" y2="150" stroke="#ddd" />
    <text v-for="t in yTicks" :key="t" x="30" :y="153 - ((t - min) / range) * 130" text-anchor="end" font-size="10" fill="#999">{{ t.toFixed(1) }}</text>
    <polyline :points="polyline" fill="none" stroke="#e8873a" stroke-width="2.5" stroke-linejoin="round" />
    <circle v-for="p in points" :key="p.date" :cx="p.x" :cy="p.y" r="4" fill="#e8873a" stroke="#fff" stroke-width="1.5" />
    <text v-for="p in points" :key="'d' + p.date" :x="p.x" :y="168" text-anchor="middle" font-size="10" fill="#999">{{ p.date.slice(5) }}</text>
    <text v-for="p in points" :key="'v' + p.date" :x="p.x" :y="p.y - 8" text-anchor="middle" font-size="11" fill="#e8873a">{{ p.kg }}kg</text>
  </svg>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  weights: { type: Array, required: true } // [{date, kg}]，按日期升序
})

const min = computed(() => Math.floor((Math.min(...props.weights.map(w => w.kg)) - 0.2) * 10) / 10)
const max = computed(() => Math.ceil((Math.max(...props.weights.map(w => w.kg)) + 0.2) * 10) / 10)
const range = computed(() => Math.max(max.value - min.value, 0.1))
const yTicks = computed(() => [min.value, (min.value + max.value) / 2, max.value])

const points = computed(() => {
  const n = props.weights.length
  return props.weights.map((w, i) => ({
    ...w,
    x: 50 + (i / Math.max(n - 1, 1)) * 320,
    y: 150 - ((w.kg - min.value) / range.value) * 130
  }))
})

const polyline = computed(() => points.value.map(p => `${p.x},${p.y}`).join(' '))
</script>
