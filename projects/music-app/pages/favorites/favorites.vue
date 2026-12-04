<template>
  <view class="page">
    <view class="tabs">
      <text class="tab" :class="{ active: tab === 'song' }" @click="tab = 'song'">收藏的歌曲（{{ favSongs.length }}）</text>
      <text class="tab" :class="{ active: tab === 'mv' }" @click="tab = 'mv'">收藏的 MV（{{ favMvs.length }}）</text>
    </view>

    <view v-if="tab === 'song'">
      <view class="empty" v-if="favSongs.length === 0">
        <text>还没有收藏歌曲\n在歌曲列表或播放页点 ♡ 即可收藏</text>
      </view>
      <view class="song-row" v-for="t in favSongs" :key="t.id" @click="play(t)">
        <view class="cover" :style="{ background: grad(t) }">{{ t.title.slice(0, 1) }}</view>
        <view class="row-info">
          <text class="row-title">{{ t.title }}</text>
          <text class="row-sub">{{ t.artist }}</text>
        </view>
        <text class="row-play">{{ playingId === t.id && player.playing ? '❚❚' : '▶' }}</text>
        <text class="row-del" @click.stop="unfavSong(t.id)">✕</text>
      </view>
    </view>

    <view v-if="tab === 'mv'">
      <view class="empty" v-if="favMvs.length === 0">
        <text>还没有收藏 MV\n在 MV 列表或播放页点 ♡ 即可收藏</text>
      </view>
      <view class="mv-card" v-for="m in favMvs" :key="m.id" @click="goMv(m.id)">
        <view class="mv-cover" :style="{ background: grad(m) }">
          <text class="mv-play">▶</text>
          <text class="mv-time">{{ m.durationText }}</text>
        </view>
        <text class="mv-title">{{ m.title }}</text>
        <text class="mv-sub">{{ m.artist }}</text>
        <text class="mv-del" @click.stop="unfavMv(m.id)">取消收藏 ✕</text>
      </view>
    </view>

    <view class="spacer"></view>
    <PlayerBar />
  </view>
</template>

<script>
import { TRACKS, MVS } from '../../common/data.js'
import { player, playTrack } from '../../common/player.js'
import { getFavSongs, getFavMvs, toggleFav } from '../../common/favorites.js'
import PlayerBar from '../../components/PlayerBar.vue'

export default {
  components: { PlayerBar },
  data() {
    return { player, tab: 'song', tick: 0 }
  },
  computed: {
    favSongs() { void this.tick; return getFavSongs(TRACKS) },
    favMvs() { void this.tick; return getFavMvs(MVS) },
    playingId() { return this.player.current ? this.player.current.id : -1 }
  },
  onShow() {
    // 每次进入页面重新读一次本地存储，避免从详情页回来后收藏没刷新
    this.tick++
  },
  methods: {
    grad(item) {
      return 'linear-gradient(135deg,' + item.colors[0] + ',' + item.colors[1] + ')'
    },
    play(t) { playTrack(t, this.favSongs) },
    goMv(id) { uni.navigateTo({ url: '/pages/mv-detail/mv-detail?id=' + id }) },
    unfavSong(id) { toggleFav('song', id); this.tick++ },
    unfavMv(id) { toggleFav('mv', id); this.tick++ }
  }
}
</script>

<style scoped>
.page { background-color: #0f1115; min-height: 100vh; padding: 30rpx; }
.tabs { display: flex; background-color: #1a1d24; border-radius: 16rpx; padding: 8rpx; }
.tab { flex: 1; text-align: center; padding: 18rpx 0; font-size: 24rpx; color: #8a90a3; border-radius: 12rpx; }
.tab.active { background-color: #7c5cff; color: #fff; }
.empty { text-align: center; color: #8a90a3; font-size: 26rpx; line-height: 1.9; padding: 100rpx 20rpx; white-space: pre-line; }
.song-row { display: flex; align-items: center; background-color: #1a1d24; border-radius: 20rpx; padding: 20rpx; margin-top: 16rpx; }
.cover { width: 88rpx; height: 88rpx; border-radius: 14rpx; color: #fff; font-size: 34rpx; font-weight: bold; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.row-info { flex: 1; margin-left: 20rpx; overflow: hidden; }
.row-title { font-size: 28rpx; color: #fff; display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.row-sub { font-size: 22rpx; color: #8a90a3; display: block; margin-top: 8rpx; }
.row-play { color: #7c5cff; font-size: 26rpx; width: 52rpx; text-align: center; }
.row-del { color: #8a90a3; font-size: 26rpx; width: 52rpx; text-align: center; }
.mv-card { margin-top: 24rpx; }
.mv-cover { height: 200rpx; border-radius: 16rpx; display: flex; align-items: center; justify-content: center; position: relative; }
.mv-play { color: #fff; font-size: 44rpx; opacity: 0.9; }
.mv-time { position: absolute; right: 12rpx; bottom: 10rpx; font-size: 20rpx; color: #fff; background-color: rgba(0,0,0,0.45); padding: 4rpx 10rpx; border-radius: 10rpx; }
.mv-title { font-size: 26rpx; color: #fff; display: block; margin-top: 12rpx; }
.mv-sub { font-size: 22rpx; color: #8a90a3; display: block; margin-top: 6rpx; }
.mv-del { font-size: 22rpx; color: #ff6b81; display: block; margin-top: 8rpx; }
.spacer { height: 260rpx; }
</style>
