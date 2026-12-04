<template>
  <view class="page">
    <view class="search-box">
      <input v-model="keyword" placeholder="搜索歌曲名 / 歌手" class="search-input" @input="onInput" confirm-type="search" @confirm="onInput" />
      <text v-if="keyword" class="clear" @click="clearKeyword">✕</text>
    </view>

    <view class="count" v-if="keyword">找到 {{ filtered.length }} 首</view>
    <view class="empty" v-if="filtered.length === 0">
      <text>没有找到相关歌曲，换个关键词试试</text>
    </view>

    <view class="song-row" v-for="(t, i) in filtered" :key="t.id" @click="play(t)">
      <text class="rank">{{ i + 1 }}</text>
      <view class="cover" :style="{ background: grad(t) }">{{ t.title.slice(0, 1) }}</view>
      <view class="row-info">
        <text class="row-title">{{ t.title }}</text>
        <text class="row-sub">{{ t.artist }} · {{ t.album }} · {{ t.tag }}</text>
      </view>
      <text class="row-fav" @click.stop="favSong(t.id)">{{ isFavSong(t.id) ? '♥' : '♡' }}</text>
      <text class="row-play">{{ playingId === t.id && player.playing ? '❚❚' : '▶' }}</text>
    </view>

    <view class="spacer"></view>
    <PlayerBar />
  </view>
</template>

<script>
import { TRACKS } from '../../common/data.js'
import { player, playTrack } from '../../common/player.js'
import { isFav, toggleFav } from '../../common/favorites.js'
import PlayerBar from '../../components/PlayerBar.vue'

export default {
  components: { PlayerBar },
  data() {
    return { player, keyword: '', tracks: TRACKS, favTick: 0 }
  },
  computed: {
    filtered() {
      const k = this.keyword.trim().toLowerCase()
      if (!k) return this.tracks
      return this.tracks.filter(t =>
        t.title.toLowerCase().includes(k) ||
        t.artist.toLowerCase().includes(k) ||
        t.tag.toLowerCase().includes(k)
      )
    },
    playingId() { return this.player.current ? this.player.current.id : -1 }
  },
  methods: {
    grad(item) {
      return 'linear-gradient(135deg,' + item.colors[0] + ',' + item.colors[1] + ')'
    },
    onInput() {},
    clearKeyword() { this.keyword = '' },
    play(t) { playTrack(t, this.filtered) },
    isFavSong(id) { void this.favTick; return isFav('song', id) },
    favSong(id) { toggleFav('song', id); this.favTick++ }
  }
}
</script>

<style scoped>
.page { background-color: #0f1115; min-height: 100vh; padding: 30rpx; }
.search-box { display: flex; align-items: center; background-color: #1a1d24; border-radius: 40rpx; padding: 0 24rpx; border: 1rpx solid #2c3145; }
.search-input { flex: 1; height: 76rpx; color: #fff; font-size: 26rpx; }
.clear { color: #8a90a3; font-size: 28rpx; padding: 0 10rpx; }
.count { font-size: 22rpx; color: #8a90a3; margin: 24rpx 0 10rpx; }
.empty { text-align: center; color: #8a90a3; font-size: 26rpx; padding: 80rpx 0; }
.song-row { display: flex; align-items: center; background-color: #1a1d24; border-radius: 20rpx; padding: 20rpx; margin-bottom: 16rpx; }
.rank { width: 44rpx; text-align: center; color: #8a90a3; font-size: 26rpx; flex-shrink: 0; }
.cover { width: 88rpx; height: 88rpx; border-radius: 14rpx; color: #fff; font-size: 34rpx; font-weight: bold; display: flex; align-items: center; justify-content: center; flex-shrink: 0; margin-left: 8rpx; }
.row-info { flex: 1; margin-left: 20rpx; overflow: hidden; }
.row-title { font-size: 28rpx; color: #fff; display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.row-sub { font-size: 22rpx; color: #8a90a3; display: block; margin-top: 8rpx; }
.row-fav { color: #ff6b81; font-size: 34rpx; width: 56rpx; text-align: center; }
.row-play { color: #7c5cff; font-size: 26rpx; width: 56rpx; text-align: center; }
.spacer { height: 260rpx; }
</style>
