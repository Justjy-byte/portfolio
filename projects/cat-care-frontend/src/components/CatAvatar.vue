<template>
  <!-- 白猫头像：纯 SVG 手绘，白毛、金色眼睛、粉色耳朵和鼻子，不用任何真实照片 -->
  <svg viewBox="0 0 120 120" :width="size" :height="size" role="img" aria-label="白猫头像">
    <circle cx="60" cy="66" r="44" fill="#ffffff" stroke="#f0e2d4" stroke-width="2" />
    <!-- 耳朵 -->
    <path d="M24 42 L18 8 L50 26 Z" fill="#ffffff" stroke="#f0e2d4" stroke-width="2" stroke-linejoin="round" />
    <path d="M96 42 L102 8 L70 26 Z" fill="#ffffff" stroke="#f0e2d4" stroke-width="2" stroke-linejoin="round" />
    <path d="M27 36 L24 16 L42 27 Z" fill="#f7b8c4" />
    <path d="M93 36 L96 16 L78 27 Z" fill="#f7b8c4" />
    <!-- 眼睛：金色 -->
    <ellipse cx="43" cy="62" rx="8" ry="10" fill="#e8a91c" />
    <ellipse cx="77" cy="62" rx="8" ry="10" fill="#e8a91c" />
    <ellipse cx="43" cy="62" rx="3.5" ry="6" fill="#3a2c14" />
    <ellipse cx="77" cy="62" rx="3.5" ry="6" fill="#3a2c14" />
    <circle cx="45.5" cy="58" r="2" fill="#ffffff" />
    <circle cx="79.5" cy="58" r="2" fill="#ffffff" />
    <!-- 鼻子：粉色 -->
    <path d="M54 78 L66 78 L60 86 Z" fill="#f28ba0" stroke="#e56b84" stroke-width="1" stroke-linejoin="round" />
    <path d="M60 86 Q60 94 52 94 M60 86 Q60 94 68 94" fill="none" stroke="#d8c3b2" stroke-width="2" stroke-linecap="round" />
    <!-- 胡须 -->
    <path d="M18 78 L40 82 M20 90 L40 86 M102 78 L80 82 M100 90 L80 86" stroke="#d8c3b2" stroke-width="1.5" stroke-linecap="round" />
  </svg>
</template>

<script setup>
defineProps({ size: { type: Number, default: 96 } })
</script>
