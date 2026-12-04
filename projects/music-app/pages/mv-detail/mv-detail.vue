<template>
  <view class="page">
    <video :src="mv.video" class="player" controls autoplay :poster="''" @error="onVideoError"></video>
    <view class="info">
      <text class="title">{{ mv.title }}</text>
      <text class="artist">{{ mv.artist }}</text>
      <text class="note">{{ mv.note }} · {{ mv.durationText }}</text>
    </view>
    <view class="actions">
      <view class="action-btn" :class="{ active: favState }" @click="fav">{{ favState ? '♥ 已收藏' : '♡ 收藏' }}</view>
      <view class="action-btn" @click="goList">返回 MV 列表</view>
    </view>
    <view class="section">
      <text class="section-title">更多 MV</text>
      <view class="mv-row" v-for="m in others" :key="m.id" @click="goOther(m.id)">
        <view class="mv-cover" :style="{ background: grad(m) }"><text class="mv-play">▶</text></view>
        <view class="row-info">
          <text class="row-title">{{ m.title }}</text>
          <text class="row-sub">{{ m.artist }} · {{ m.durationText }}</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import { MVS } from '../../common/data.js'
import { isFav, toggleFav } from '../../common/favorites.js'

export default {
  data() {
    return { mvs: MVS, mvId: 1, favTick: 0 }
  },
  computed: {
    mv() {
      return this.mvs.find(m => m.id === Number(this.mvId)) || this.mvs[0]
    },
    others() {
      return this.mvs.filter(m => m.id !== this.mv.id)
    },
    favState() {
      void this.favTick
      return isFav('mv', this.mv.id)
    }
  },
  onLoad(options) {
    // 只用 id 查数据，不再从 URL 传 mp4 路径：
    // 原项目从 search 页跳转时没传 mp4，decodeURIComponent(undefined) 会得到 "undefined"，视频必然播不出来。
    if (options.id) this.mvId = options.id
  },
  methods: {
    grad(m) {
      return 'linear-gradient(135deg,' + m.colors[0] + ',' + m.colors[1] + ')'
    },
    fav() {
      toggleFav('mv', this.mv.id)
      this.favTick++
    },
    goList() {
      uni.switchTab({ url: '/pages/mv-list/mv-list' })
    },
    goOther(id) {
      this.mvId = id
      uni.navigateTo({ url: '/pages/mv-detail/mv-detail?id=' + id })
    },
    onVideoError() {
      uni.showToast({ title: '视频加载失败，请检查网络', icon: 'none' })
    }
  }
}
</script>

<style scoped>
.page { background-color: #0f1115; min-height: 100vh; padding: 30rpx; }
.player { width: 100%; height: 380rpx; border-radius: 20rpx; background-color: #000; }
.info { margin-top: 28rpx; text-align: center; }
.title { font-size: 34rpx; font-weight: bold; color: #fff; display: block; }
.artist { font-size: 26rpx; color: #8a90a3; display: block; margin-top: 10rpx; }
.note { font-size: 22rpx; color: #6b7080; display: block; margin-top: 8rpx; }
.actions { display: flex; gap: 20rpx; margin-top: 32rpx; }
.action-btn { flex: 1; text-align: center; padding: 22rpx 0; border-radius: 40rpx; background-color: #1e2230; color: #fff; font-size: 26rpx; border: 1rpx solid #2c3145; }
.action-btn.active { color: #ff6b81; border-color: #ff6b81; }
.section { margin-top: 48rpx; }
.section-title { font-size: 30rpx; font-weight: bold; color: #fff; display: block; margin-bottom: 20rpx; }
.mv-row { display: flex; align-items: center; background-color: #1a1d24; border-radius: 20rpx; padding: 20rpx; margin-bottom: 16rpx; }
.mv-cover { width: 140rpx; height: 90rpx; border-radius: 12rpx; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.mv-play { color: #fff; font-size: 30rpx; }
.row-info { flex: 1; margin-left: 20rpx; }
.row-title { font-size: 26rpx; color: #fff; display: block; }
.row-sub { font-size: 22rpx; color: #8a90a3; display: block; margin-top: 6rpx; }
</style>
