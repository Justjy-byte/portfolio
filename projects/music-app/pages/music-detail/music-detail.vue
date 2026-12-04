<template>
  <view class="page">
    <view class="cover-wrap">
      <view class="cover-big" :style="{ background: grad }">
        <text class="cover-letter">{{ track.title.slice(0, 1) }}</text>
      </view>
    </view>
    <view class="info">
      <text class="title">{{ track.title }}</text>
      <text class="artist">{{ track.artist }} · {{ track.album }}</text>
      <text class="tag">{{ track.tag }} · 演示音频</text>
    </view>

    <view class="progress-wrap">
      <slider :value="progressPct" :min="0" :max="100" activeColor="#7c5cff" backgroundColor="#2c3145" block-size="16" @change="onSeek" />
      <view class="time-row">
        <text>{{ formatTime(player.currentTime) }}</text>
        <text>{{ formatTime(player.duration) }}</text>
      </view>
    </view>

    <view class="controls">
      <view class="ctl-btn" @click="toggleMode">{{ player.mode === 'loop' ? '↻ 循环' : '¹ 单曲' }}</view>
      <view class="ctl-btn big" @click="playPrev">|◀</view>
      <view class="play-btn" @click="playThis">{{ isThisPlaying ? '❚❚' : '▶' }}</view>
      <view class="ctl-btn big" @click="playNext">▶|</view>
      <view class="ctl-btn" @click="fav">{{ favState ? '♥ 已收藏' : '♡ 收藏' }}</view>
    </view>

    <view class="section">
      <text class="section-title">播放列表</text>
      <view class="song-row" v-for="t in tracks" :key="t.id" @click="play(t)">
        <view class="cover" :style="{ background: gradOf(t) }">{{ t.title.slice(0, 1) }}</view>
        <view class="row-info">
          <text class="row-title">{{ t.title }}</text>
          <text class="row-sub">{{ t.artist }}</text>
        </view>
        <text class="row-play">{{ player.current && player.current.id === t.id && player.playing ? '❚❚' : '▶' }}</text>
      </view>
    </view>
  </view>
</template>

<script>
import { TRACKS, formatTime } from '../../common/data.js'
import { player, playTrack, togglePlay, playNext, playPrev, seekTo, toggleMode } from '../../common/player.js'
import { isFav, toggleFav } from '../../common/favorites.js'

export default {
  data() {
    return { player, tracks: TRACKS, trackId: 1, favTick: 0 }
  },
  computed: {
    track() {
      return this.tracks.find(t => t.id === Number(this.trackId)) || this.tracks[0]
    },
    grad() {
      return 'linear-gradient(135deg,' + this.track.colors[0] + ',' + this.track.colors[1] + ')'
    },
    progressPct() {
      if (!this.player.duration) return 0
      return (this.player.currentTime / this.player.duration) * 100
    },
    favState() {
      void this.favTick
      return isFav('song', this.track.id)
    },
    // 只有当前这首在播才算“正在播放”，避免从别的歌切过来时按钮状态错乱
    isThisPlaying() {
      return this.player.current && this.player.current.id === this.track.id && this.player.playing
    }
  },
  onLoad(options) {
    if (options.id) this.trackId = options.id
  },
  methods: {
    formatTime,
    togglePlay,
    playNext,
    playPrev,
    toggleMode,
    // 点播放时：不是这首就从这首开始播，是这首才切换暂停/继续
    playThis() {
      if (!this.player.current || this.player.current.id !== this.track.id) {
        playTrack(this.track, this.tracks)
      } else {
        togglePlay()
      }
    },
    gradOf(t) {
      return 'linear-gradient(135deg,' + t.colors[0] + ',' + t.colors[1] + ')'
    },
    play(t) {
      this.trackId = t.id
      playTrack(t, this.tracks)
    },
    onSeek(e) {
      if (!this.player.duration) return
      seekTo((e.detail.value / 100) * this.player.duration)
    },
    fav() {
      const nowFav = toggleFav('song', this.track.id)
      this.favTick++
      uni.showToast({ title: nowFav ? '收藏成功' : '已取消收藏', icon: 'none' })
    }
  }
}
</script>

<style scoped>
.page { background-color: #0f1115; min-height: 100vh; padding: 40rpx 30rpx; }
.cover-wrap { display: flex; justify-content: center; margin-top: 20rpx; }
.cover-big { width: 440rpx; height: 440rpx; border-radius: 32rpx; display: flex; align-items: center; justify-content: center; box-shadow: 0 16rpx 50rpx rgba(0,0,0,0.5); }
.cover-letter { color: #fff; font-size: 150rpx; font-weight: bold; }
.info { text-align: center; margin-top: 36rpx; }
.title { font-size: 36rpx; font-weight: bold; color: #fff; display: block; }
.artist { font-size: 26rpx; color: #8a90a3; display: block; margin-top: 12rpx; }
.tag { font-size: 22rpx; color: #6b7080; display: block; margin-top: 8rpx; }
.progress-wrap { margin-top: 44rpx; }
.time-row { display: flex; justify-content: space-between; font-size: 22rpx; color: #8a90a3; margin-top: 8rpx; }
.controls { display: flex; justify-content: space-between; align-items: center; margin-top: 36rpx; }
.ctl-btn { font-size: 24rpx; color: #c6cad8; width: 110rpx; text-align: center; }
.ctl-btn.big { font-size: 40rpx; color: #fff; }
.play-btn { width: 120rpx; height: 120rpx; border-radius: 50%; background-color: #7c5cff; color: #fff; font-size: 44rpx; display: flex; align-items: center; justify-content: center; }
.section { margin-top: 56rpx; }
.section-title { font-size: 30rpx; font-weight: bold; color: #fff; display: block; margin-bottom: 20rpx; }
.song-row { display: flex; align-items: center; background-color: #1a1d24; border-radius: 20rpx; padding: 20rpx; margin-bottom: 16rpx; }
.cover { width: 80rpx; height: 80rpx; border-radius: 12rpx; color: #fff; font-size: 30rpx; font-weight: bold; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.row-info { flex: 1; margin-left: 20rpx; overflow: hidden; }
.row-title { font-size: 26rpx; color: #fff; display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.row-sub { font-size: 22rpx; color: #8a90a3; display: block; margin-top: 6rpx; }
.row-play { color: #7c5cff; font-size: 24rpx; width: 52rpx; text-align: center; }
</style>
