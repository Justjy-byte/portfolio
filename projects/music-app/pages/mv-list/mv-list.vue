<template>
  <view class="page">
    <view class="search-box">
      <input v-model="keyword" placeholder="搜索 MV 名称" class="search-input" confirm-type="search" />
      <text v-if="keyword" class="clear" @click="keyword = ''">✕</text>
    </view>
    <view class="count" v-if="keyword">找到 {{ filtered.length }} 个 MV</view>
    <view class="empty" v-if="filtered.length === 0">
      <text>没有找到相关 MV</text>
    </view>
    <view class="mv-grid">
      <view class="mv-card" v-for="m in filtered" :key="m.id" @click="goDetail(m.id)">
        <view class="mv-cover" :style="{ background: grad(m) }">
          <text class="mv-play">▶</text>
          <text class="mv-time">{{ m.durationText }}</text>
        </view>
        <view class="mv-info">
          <text class="mv-title">{{ m.title }}</text>
          <text class="mv-sub">{{ m.artist }} · {{ m.note }}</text>
        </view>
        <text class="mv-fav" @click.stop="favMv(m.id)">{{ isFavMv(m.id) ? '♥' : '♡' }}</text>
      </view>
    </view>
    <view class="spacer"></view>
    <PlayerBar />
  </view>
</template>

<script>
import { MVS } from '../../common/data.js'
import { isFav, toggleFav } from '../../common/favorites.js'
import PlayerBar from '../../components/PlayerBar.vue'

export default {
  components: { PlayerBar },
  data() {
    return { keyword: '', mvs: MVS, favTick: 0 }
  },
  computed: {
    filtered() {
      const k = this.keyword.trim().toLowerCase()
      if (!k) return this.mvs
      return this.mvs.filter(m =>
        m.title.toLowerCase().includes(k) || m.artist.toLowerCase().includes(k)
      )
    }
  },
  methods: {
    grad(item) {
      return 'linear-gradient(135deg,' + item.colors[0] + ',' + item.colors[1] + ')'
    },
    goDetail(id) {
      uni.navigateTo({ url: '/pages/mv-detail/mv-detail?id=' + id })
    },
    isFavMv(id) { void this.favTick; return isFav('mv', id) },
    favMv(id) { toggleFav('mv', id); this.favTick++ }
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
.mv-grid { display: flex; flex-wrap: wrap; justify-content: space-between; margin-top: 10rpx; }
.mv-card { width: 48%; margin-bottom: 28rpx; position: relative; }
.mv-cover { height: 190rpx; border-radius: 16rpx; display: flex; align-items: center; justify-content: center; position: relative; }
.mv-play { color: #fff; font-size: 44rpx; opacity: 0.9; }
.mv-time { position: absolute; right: 12rpx; bottom: 10rpx; font-size: 20rpx; color: #fff; background-color: rgba(0,0,0,0.45); padding: 4rpx 10rpx; border-radius: 10rpx; }
.mv-info { margin-top: 12rpx; padding-right: 50rpx; }
.mv-title { font-size: 26rpx; color: #fff; display: block; }
.mv-sub { font-size: 22rpx; color: #8a90a3; display: block; margin-top: 6rpx; }
.mv-fav { position: absolute; right: 0; bottom: 44rpx; color: #ff6b81; font-size: 32rpx; width: 48rpx; text-align: center; }
.spacer { height: 260rpx; }
</style>
