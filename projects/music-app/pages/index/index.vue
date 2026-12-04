<template>
  <view class="page">
    <view class="hero">
      <text class="hero-title">音乐播放器</text>
      <text class="hero-sub">演示曲目 · 免费样例音频 · 可直接播放</text>
      <view class="hero-actions">
        <view class="hero-btn primary" @click="playAll">▶ 全部播放</view>
        <view class="hero-btn" @click="goSearch">搜索歌曲 / MV</view>
      </view>
    </view>

    <view class="section">
      <view class="section-head">
        <text class="section-title">推荐歌曲</text>
        <text class="more" @click="goList">更多 ›</text>
      </view>
      <view class="song-row" v-for="t in recommendTracks" :key="t.id" @click="play(t)">
        <view class="cover" :style="{ background: grad(t) }">{{ t.title.slice(0, 1) }}</view>
        <view class="row-info">
          <text class="row-title">{{ t.title }}</text>
          <text class="row-sub">{{ t.artist }} · {{ t.tag }}</text>
        </view>
        <text class="row-fav" @click.stop="favSong(t.id)">{{ isFavSong(t.id) ? '♥' : '♡' }}</text>
        <text class="row-play">{{ playingId === t.id && player.playing ? '❚❚' : '▶' }}</text>
      </view>
    </view>

    <view class="section">
      <view class="section-head">
        <text class="section-title">推荐 MV</text>
        <text class="more" @click="goMvList">更多 ›</text>
      </view>
      <view class="mv-grid">
        <view class="mv-card" v-for="m in recommendMvs" :key="m.id" @click="goMv(m.id)">
          <view class="mv-cover" :style="{ background: grad(m) }">
            <text class="mv-play">▶</text>
            <text class="mv-time">{{ m.durationText }}</text>
          </view>
          <text class="mv-title">{{ m.title }}</text>
          <text class="mv-sub">{{ m.artist }}</text>
        </view>
      </view>
    </view>

    <view class="tip">提示：演示音频来自 SoundHelix 免费样例，MV 来自 Blender 开源电影；换成自己的歌见 README。</view>
    <view class="spacer"></view>
    <PlayerBar />
  </view>
</template>

<script>
import { TRACKS, MVS } from '../../common/data.js'
import { player, playTrack } from '../../common/player.js'
import { isFav, toggleFav } from '../../common/favorites.js'
import PlayerBar from '../../components/PlayerBar.vue'

export default {
  components: { PlayerBar },
  data() {
    return { player, tracks: TRACKS, mvs: MVS, favTick: 0 }
  },
  computed: {
    recommendTracks() { return this.tracks.slice(0, 4) },
    recommendMvs() { return this.mvs.slice(0, 4) },
    playingId() { return this.player.current ? this.player.current.id : -1 }
  },
  methods: {
    grad(item) {
      return 'linear-gradient(135deg,' + item.colors[0] + ',' + item.colors[1] + ')'
    },
    play(t) { playTrack(t, this.tracks) },
    playAll() { playTrack(this.tracks[0], this.tracks) },
    isFavSong(id) { void this.favTick; return isFav('song', id) },
    favSong(id) {
      toggleFav('song', id)
      this.favTick++
    },
    goList() { uni.switchTab({ url: '/pages/music-list/music-list' }) },
    goMvList() { uni.switchTab({ url: '/pages/mv-list/mv-list' }) },
    goSearch() { uni.switchTab({ url: '/pages/search/search' }) },
    goMv(id) { uni.navigateTo({ url: '/pages/mv-detail/mv-detail?id=' + id }) }
  }
}
</script>

<style scoped>
.page { background-color: #0f1115; min-height: 100vh; padding: 30rpx 30rpx 0; }
.hero { padding: 30rpx 0 10rpx; }
.hero-title { font-size: 52rpx; font-weight: bold; color: #fff; display: block; }
.hero-sub { font-size: 24rpx; color: #8a90a3; display: block; margin-top: 12rpx; }
.hero-actions { display: flex; gap: 20rpx; margin-top: 30rpx; }
.hero-btn { padding: 20rpx 34rpx; border-radius: 40rpx; background-color: #1e2230; color: #fff; font-size: 26rpx; border: 1rpx solid #2c3145; }
.hero-btn.primary { background-color: #7c5cff; border-color: #7c5cff; }
.section { margin-top: 44rpx; }
.section-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20rpx; }
.section-title { font-size: 32rpx; font-weight: bold; color: #fff; }
.more { font-size: 24rpx; color: #8a90a3; }
.song-row { display: flex; align-items: center; background-color: #1a1d24; border-radius: 20rpx; padding: 20rpx; margin-bottom: 16rpx; }
.cover { width: 88rpx; height: 88rpx; border-radius: 14rpx; color: #fff; font-size: 34rpx; font-weight: bold; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.row-info { flex: 1; margin-left: 20rpx; overflow: hidden; }
.row-title { font-size: 28rpx; color: #fff; display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.row-sub { font-size: 22rpx; color: #8a90a3; display: block; margin-top: 8rpx; }
.row-fav { color: #ff6b81; font-size: 34rpx; width: 56rpx; text-align: center; }
.row-play { color: #7c5cff; font-size: 26rpx; width: 56rpx; text-align: center; }
.mv-grid { display: flex; flex-wrap: wrap; justify-content: space-between; }
.mv-card { width: 48%; margin-bottom: 24rpx; }
.mv-cover { height: 180rpx; border-radius: 16rpx; display: flex; align-items: center; justify-content: center; position: relative; }
.mv-play { color: #fff; font-size: 44rpx; opacity: 0.9; }
.mv-time { position: absolute; right: 12rpx; bottom: 10rpx; font-size: 20rpx; color: #fff; background-color: rgba(0,0,0,0.45); padding: 4rpx 10rpx; border-radius: 10rpx; }
.mv-title { font-size: 26rpx; color: #fff; display: block; margin-top: 12rpx; }
.mv-sub { font-size: 22rpx; color: #8a90a3; display: block; margin-top: 6rpx; }
.tip { font-size: 22rpx; color: #6b7080; line-height: 1.7; margin-top: 20rpx; }
.spacer { height: 260rpx; }
</style>
