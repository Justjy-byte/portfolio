<template>
  <view class="page">
    <view class="search-box">
      <input v-model="keyword" placeholder="搜索歌曲 / MV（名字或歌手）" class="search-input" confirm-type="search" @confirm="doSearch" @input="onInput" />
      <view class="search-btn" @click="doSearch">搜索</view>
      <text v-if="keyword" class="clear" @click="clearAll">✕</text>
    </view>

    <view class="history" v-if="!searched && history.length">
      <text class="history-title">搜索历史</text>
      <view class="history-tags">
        <text class="history-tag" v-for="h in history" :key="h" @click="searchWord(h)">{{ h }}</text>
        <text class="history-clear" @click="clearHistory">清空</text>
      </view>
    </view>

    <view class="tabs">
      <text class="tab" :class="{ active: tab === 'song' }" @click="tab = 'song'">歌曲（{{ songResults.length }}）</text>
      <text class="tab" :class="{ active: tab === 'mv' }" @click="tab = 'mv'">MV（{{ mvResults.length }}）</text>
    </view>

    <view v-if="searched && tab === 'song'">
      <view class="empty" v-if="songResults.length === 0"><text>没有找到相关歌曲</text></view>
      <view class="song-row" v-for="t in songResults" :key="t.id" @click="play(t)">
        <view class="cover" :style="{ background: grad(t) }">{{ t.title.slice(0, 1) }}</view>
        <view class="row-info">
          <text class="row-title">{{ t.title }}</text>
          <text class="row-sub">{{ t.artist }} · {{ t.tag }}</text>
        </view>
        <text class="row-play">{{ playingId === t.id && player.playing ? '❚❚' : '▶' }}</text>
      </view>
    </view>

    <view v-if="searched && tab === 'mv'">
      <view class="empty" v-if="mvResults.length === 0"><text>没有找到相关 MV</text></view>
      <view class="mv-card" v-for="m in mvResults" :key="m.id" @click="goMv(m.id)">
        <view class="mv-cover" :style="{ background: grad(m) }">
          <text class="mv-play">▶</text>
          <text class="mv-time">{{ m.durationText }}</text>
        </view>
        <text class="mv-title">{{ m.title }}</text>
        <text class="mv-sub">{{ m.artist }}</text>
      </view>
    </view>

    <view class="hint" v-if="!searched">输入关键词后点搜索，会同时在歌曲和 MV 里找；点“歌曲 / MV”切换结果。</view>
    <view class="spacer"></view>
    <PlayerBar />
  </view>
</template>

<script>
import { TRACKS, MVS } from '../../common/data.js'
import { player, playTrack } from '../../common/player.js'
import PlayerBar from '../../components/PlayerBar.vue'

const HISTORY_KEY = 'music-search-history-v2'

export default {
  components: { PlayerBar },
  data() {
    return {
      player,
      keyword: '',
      tab: 'song',
      searched: false,
      songResults: [],
      mvResults: [],
      history: []
    }
  },
  computed: {
    playingId() { return this.player.current ? this.player.current.id : -1 }
  },
  onShow() {
    try { this.history = uni.getStorageSync(HISTORY_KEY) || [] } catch (e) { this.history = [] }
  },
  methods: {
    grad(item) {
      return 'linear-gradient(135deg,' + item.colors[0] + ',' + item.colors[1] + ')'
    },
    onInput() {
      if (!this.keyword.trim()) {
        this.searched = false
        this.songResults = []
        this.mvResults = []
      }
    },
    doSearch() {
      const k = this.keyword.trim().toLowerCase()
      if (!k) {
        uni.showToast({ title: '请输入搜索关键词', icon: 'none' })
        return
      }
      this.songResults = TRACKS.filter(t =>
        t.title.toLowerCase().includes(k) ||
        t.artist.toLowerCase().includes(k) ||
        t.tag.toLowerCase().includes(k)
      )
      this.mvResults = MVS.filter(m =>
        m.title.toLowerCase().includes(k) ||
        m.artist.toLowerCase().includes(k)
      )
      this.searched = true
      this.saveHistory(this.keyword.trim())
      uni.showToast({ title: '找到 ' + (this.songResults.length + this.mvResults.length) + ' 条结果', icon: 'none' })
    },
    searchWord(w) {
      this.keyword = w
      this.doSearch()
    },
    saveHistory(word) {
      let h = [word].concat(this.history.filter(x => x !== word)).slice(0, 8)
      this.history = h
      try { uni.setStorageSync(HISTORY_KEY, h) } catch (e) {}
    },
    clearHistory() {
      this.history = []
      try { uni.removeStorageSync(HISTORY_KEY) } catch (e) {}
    },
    clearAll() {
      this.keyword = ''
      this.searched = false
      this.songResults = []
      this.mvResults = []
    },
    play(t) { playTrack(t, this.songResults) },
    goMv(id) { uni.navigateTo({ url: '/pages/mv-detail/mv-detail?id=' + id }) }
  }
}
</script>

<style scoped>
.page { background-color: #0f1115; min-height: 100vh; padding: 30rpx; }
.search-box { display: flex; align-items: center; background-color: #1a1d24; border-radius: 40rpx; padding: 0 12rpx 0 24rpx; border: 1rpx solid #2c3145; }
.search-input { flex: 1; height: 76rpx; color: #fff; font-size: 26rpx; }
.search-btn { background-color: #7c5cff; color: #fff; font-size: 26rpx; padding: 14rpx 28rpx; border-radius: 30rpx; }
.clear { color: #8a90a3; font-size: 28rpx; padding: 0 14rpx; }
.history { margin-top: 28rpx; }
.history-title { font-size: 24rpx; color: #8a90a3; }
.history-tags { display: flex; flex-wrap: wrap; gap: 16rpx; margin-top: 16rpx; }
.history-tag { background-color: #1a1d24; color: #c6cad8; font-size: 24rpx; padding: 12rpx 24rpx; border-radius: 30rpx; }
.history-clear { color: #6b7080; font-size: 24rpx; padding: 12rpx 0; }
.tabs { display: flex; background-color: #1a1d24; border-radius: 16rpx; margin-top: 28rpx; padding: 8rpx; }
.tab { flex: 1; text-align: center; padding: 18rpx 0; font-size: 26rpx; color: #8a90a3; border-radius: 12rpx; }
.tab.active { background-color: #7c5cff; color: #fff; }
.empty { text-align: center; color: #8a90a3; font-size: 26rpx; padding: 80rpx 0; }
.song-row { display: flex; align-items: center; background-color: #1a1d24; border-radius: 20rpx; padding: 20rpx; margin-top: 16rpx; }
.cover { width: 88rpx; height: 88rpx; border-radius: 14rpx; color: #fff; font-size: 34rpx; font-weight: bold; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.row-info { flex: 1; margin-left: 20rpx; overflow: hidden; }
.row-title { font-size: 28rpx; color: #fff; display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.row-sub { font-size: 22rpx; color: #8a90a3; display: block; margin-top: 8rpx; }
.row-play { color: #7c5cff; font-size: 26rpx; width: 56rpx; text-align: center; }
.mv-card { margin-top: 24rpx; }
.mv-cover { height: 200rpx; border-radius: 16rpx; display: flex; align-items: center; justify-content: center; position: relative; }
.mv-play { color: #fff; font-size: 44rpx; opacity: 0.9; }
.mv-time { position: absolute; right: 12rpx; bottom: 10rpx; font-size: 20rpx; color: #fff; background-color: rgba(0,0,0,0.45); padding: 4rpx 10rpx; border-radius: 10rpx; }
.mv-title { font-size: 26rpx; color: #fff; display: block; margin-top: 12rpx; }
.mv-sub { font-size: 22rpx; color: #8a90a3; display: block; margin-top: 6rpx; }
.hint { font-size: 24rpx; color: #6b7080; line-height: 1.7; margin-top: 30rpx; }
.spacer { height: 260rpx; }
</style>
