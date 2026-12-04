<template>
  <!-- 通用记录列表：每行一段文字 + 一个删除按钮，喂食和健康打卡共用 -->
  <ul class="list">
    <li v-for="item in items" :key="item.id">
      <span><slot :item="item" /></span>
      <button class="danger" @click="$emit('remove', item.id)">删除</button>
    </li>
  </ul>
  <p v-if="!items.length" class="hint">暂无记录。</p>
</template>

<script setup>
defineProps({ items: { type: Array, required: true } })
defineEmits(['remove'])
</script>
