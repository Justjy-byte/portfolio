<template>
  <view class="index-containerzhuangjunyao">
    <!-- 导航栏 -->
    <view class="nav-barzhuangjunyao">
      <view class="nav-itemzhuangjunyao activezhuangjunyao" @click="toMusicList">
        <text class="nav-iconzhuangjunyao">🎵</text>
        <text class="nav-textzhuangjunyao">热门歌曲</text>
      </view>
      <view class="nav-itemzhuangjunyao" @click="toMvList">
        <text class="nav-iconzhuangjunyao">🎬</text>
        <text class="nav-textzhuangjunyao">精选MV</text>
      </view>
      <view class="nav-itemzhuangjunyao" @click="toSearch">
        <text class="nav-iconzhuangjunyao">🔍</text>
        <text class="nav-textzhuangjunyao">搜索资源</text>
      </view>
    </view>

    <!-- 推荐歌曲（“更多”跳转歌曲列表页） -->
    <view class="recommend-musiczhuangjunyao">
      <view class="section-headerzhuangjunyao">
        <text class="section-titlezhuangjunyao">推荐歌曲CIE23104</text>
        <view class="more-btnzhuangjunyao" @click="toMusicListPage">更多>></view>
      </view>
      <view class="music-itemzhuangjunyao" v-for="(music, index) in recommendMusicListzhuangjunyao" :key="index" @click="toMusicDetail(music.id)">
        <image :src="music.cover" class="music-coverzhuangjunyao" mode="widthFix"></image>
        <view class="music-infozhuangjunyao">
          <text class="music-namezhuangjunyao">{{music.name}}</text>
          <text class="music-singerzhuangjunyao">{{music.singer}}</text>
        </view>
        <text class="play-iconzhuangjunyao">▶️</text>
      </view>
    </view>

    <!-- 推荐MV（“更多”跳转MV列表页） -->
    <view class="recommend-mvzhuangjunyao">
      <view class="section-headerzhuangjunyao">
        <text class="section-titlezhuangjunyao">推荐MVCIE23104</text>
        <view class="more-btnzhuangjunyao" @click="toMvListPage">更多>></view>
      </view>
      <view class="mv-listzhuangjunyao">
        <view class="mv-itemzhuangjunyao" v-for="(mv, index) in recommendMvListzhuangjunyao" :key="index" @click="toMvDetail(mv.id)">
          <image :src="mv.cover" class="mv-coverzhuangjunyao" mode="widthFix"></image>
          <text class="mv-namezhuangjunyao">{{mv.name}}</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
export default {
  data() {
    return {
      recommendMusicListzhuangjunyao: [
        {id: 1, name: "晴天", singer: "周杰伦", cover: "/static/qingtian.jpg"},
        {id: 2, name: "花海", singer: "周杰伦", cover: "/static/huahai.jpg"},
        {id: 3, name: "七里香", singer: "周杰伦", cover: "/static/qilixiang.jpg"}
      ],
      recommendMvListzhuangjunyao: [
        {id: 1, name: "晴天MV", cover: "/static/qingtian.jpg"},
        {id: 2, name: "花海MV", cover: "/static/huahai.jpg"}
      ]
    };
  },
  methods: {
    // 导航栏：热门歌曲→tabBar歌曲列表页（用switchTab）
    toMusicList() {
      uni.switchTab({
        url: "/pages/musicListCIE23104/musicListCIE23104"
      });
    },
    // 推荐歌曲“更多”→tabBar歌曲列表页（用switchTab）
    toMusicListPage() {
      uni.switchTab({
        url: "/pages/musicListCIE23104/musicListCIE23104"
      });
    },
    // 导航栏：精选MV→tabBar MV列表页（用switchTab）
    toMvList() {
      uni.switchTab({
        url: "/pages/mvListCIE23104/mvListCIE23104"
      });
    },
    // 推荐MV“更多”→tabBar MV列表页（用switchTab）
    toMvListPage() {
      uni.switchTab({
        url: "/pages/mvListCIE23104/mvListCIE23104"
      });
    },
    // 导航栏：搜索资源→tabBar 搜索页（用switchTab）
    toSearch() {
      uni.switchTab({
        url: "/pages/searchCIE23104/searchCIE23104"
      });
    },
    // 推荐歌曲→非tabBar 歌曲详情页（继续用navigateTo）
    toMusicDetail(musicId) {
      uni.navigateTo({
        url: `/pages/musicDetailCIE23104/musicDetailCIE23104?id=${musicId}`
      });
    },
    // 推荐MV→非tabBar MV详情页（继续用navigateTo）
    toMvDetail(mvId) {
      uni.navigateTo({
        url: `/pages/mvDetailCIE23104/mvDetailCIE23104?id=${mvId}&mp4=${encodeURIComponent(this.getMvMp4(mvId))}`
      });
    },
    // 匹配MV对应的MP4路径
    getMvMp4(mvId) {
      const mvMap = {
        1: "/static/qingtian.mp4",
        2: "/static/huahai.mp4"
      };
      return mvMap[mvId] || "/static/qingtian.mp4";
    }
  }
};
</script>

<style scoped>
.index-containerzhuangjunyao {
  padding: 0 20rpx;
  background-color: #f5f5f5;
  min-height: 100vh;
}

.nav-barzhuangjunyao {
  display: flex;
  justify-content: space-around;
  background-color: #fff;
  border-radius: 10rpx;
  padding: 20rpx 0;
  margin-bottom: 20rpx;
}
.nav-itemzhuangjunyao {
  display: flex;
  flex-direction: column;
  align-items: center;
  cursor: pointer;
}
.nav-iconzhuangjunyao {
  font-size: 40rpx;
  margin-bottom: 5rpx;
}
.nav-textzhuangjunyao {
  font-size: 22rpx;
  color: #666;
}
.activezhuangjunyao .nav-textzhuangjunyao {
  color: #2f54eb;
  font-weight: bold;
}

.section-headerzhuangjunyao {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 20rpx 0;
}
.section-titlezhuangjunyao {
  font-size: 28rpx;
  font-weight: bold;
  color: #333;
}
.more-btnzhuangjunyao {
  font-size: 22rpx;
  color: #2f54eb;
  cursor: pointer;
}

.music-itemzhuangjunyao {
  display: flex;
  align-items: center;
  background-color: #fff;
  border-radius: 10rpx;
  padding: 15rpx;
  margin-bottom: 15rpx;
  cursor: pointer;
}
.music-coverzhuangjunyao {
  width: 80rpx;
  height: 80rpx;
  border-radius: 8rpx;
  object-fit: contain;
}
.music-infozhuangjunyao {
  flex: 1;
  margin-left: 20rpx;
}
.music-namezhuangjunyao {
  font-size: 26rpx;
  color: #333;
}
.music-singerzhuangjunyao {
  font-size: 22rpx;
  color: #666;
}
.play-iconzhuangjunyao {
  font-size: 28rpx;
  color: #2f54eb;
}

.mv-listzhuangjunyao {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
}
.mv-itemzhuangjunyao {
  width: 48%;
  background-color: #fff;
  border-radius: 10rpx;
  padding: 10rpx;
  margin-bottom: 20rpx;
  cursor: pointer;
}
.mv-coverzhuangjunyao {
  width: 100%;
  height: auto;
  border-radius: 8rpx;
  object-fit: contain;
}
.mv-namezhuangjunyao {
  font-size: 24rpx;
  color: #333;
  margin-top: 10rpx;
  text-align: center;
}
</style>