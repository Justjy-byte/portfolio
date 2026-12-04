<template>
  <!-- 全局底部播放条：放在每个 tab 页底部，读全局 player 状态 -->
  <view v-if="player.current" class="player-bar" @click="goDetail">
    <view class="pb-cover" :style="{ background: coverBg }">{{ coverText }}</view>
    <view class="pb-info">
      <text class="pb-title">{{ player.current.title }}</text>
      <text class="pb-artist">{{ player.current.artist }}</text>
    </view>
    <view class="pb-progress">
      <view class="pb-progress-fill" :style="{ width: progressPct + '%' }"></view>
    </view>
    <view class="pb-btn" @click.stop="togglePlay">{{ player.playing ? '❚❚' : '▶' }}</view>
    <view class="pb-btn" @click.stop="playNext">▶|</view>
  </view>
</template>

<script>
import { player, togglePlay, playNext } from '../common/player.js'
import { formatTime } from '../common/data.js'

export default {
  name: 'PlayerBar',
  data() {
    return { player }
  },
  computed: {
    coverBg() {
      const c = this.player.current.colors
      return 'linear-gradient(135deg,' + c[0] + ',' + c[1] + ')'
    },
    coverText() {
      return (this.player.current.title || '?').slice(0, 1)
    },
    progressPct() {
      if (!this.player.duration) return 0
      return Math.min(100, (this.player.currentTime / this.player.duration) * 100)
    }
  },
  methods: {
    togglePlay,
    playNext,
    formatTime,
    goDetail() {
      uni.navigateTo({
        url: '/pages/music-detail/music-detail?id=' + this.player.current.id
      })
    }
  }
}
</script>

<style scoped>
.player-bar {
  position: fixed;
  left: 20rpx;
  right: 20rpx;
  bottom: calc(120rpx + env(safe-area-inset-bottom));
  height: 110rpx;
  background-color: #1e2230;
  border: 1rpx solid #2c3145;
  border-radius: 20rpx;
  display: flex;
  align-items: center;
  padding: 0 20rpx;
  z-index: 99;
  box-shadow: 0 8rpx 30rpx rgba(0, 0, 0, 0.45);
}
.pb-cover {
  width: 72rpx;
  height: 72rpx;
  border-radius: 12rpx;
  color: #fff;
  font-size: 32rpx;
  font-weight: bold;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.pb-info {
  flex: 1;
  margin-left: 20rpx;
  overflow: hidden;
}
.pb-title {
  font-size: 26rpx;
  color: #fff;
  display: block;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.pb-artist {
  font-size: 22rpx;
  color: #8a90a3;
  display: block;
  margin-top: 6rpx;
}
.pb-progress {
  position: absolute;
  left: 20rpx;
  right: 20rpx;
  bottom: 0;
  height: 4rpx;
  background-color: #2c3145;
  border-radius: 2rpx;
  overflow: hidden;
}
.pb-progress-fill {
  height: 100%;
  background-color: #7c5cff;
}
.pb-btn {
  width: 64rpx;
  height: 64rpx;
  color: #fff;
  font-size: 28rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
</style>
