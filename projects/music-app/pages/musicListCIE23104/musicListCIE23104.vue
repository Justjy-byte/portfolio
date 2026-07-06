<template>
  <view class="music-list-containerzhuangjunyao">
    <!-- 搜索框（表单输入） -->
    <view class="search-boxzhuangjunyao">
      <input v-model="searchKeywordzhuangjunyao" placeholder="搜索歌曲CIE23104" class="search-inputzhuangjunyao" @input="filterMusicListzhuangjunyao"/>
      <button class="search-btnzhuangjunyao" @click="searchMusiczhuangjunyao">搜索</button>
    </view>

    <!-- 歌曲列表（核心列表展示） -->
    <view class="music-listzhuangjunyao">
      <view class="music-itemzhuangjunyao" v-for="(music, index) in filteredMusicListzhuangjunyao" :key="index" @click="goToMusicDetailzhuangjunyao(music.id)">
        <text class="music-indexzhuangjunyao">{{index+1}}</text>
        <image :src="music.cover" class="music-coverzhuangjunyao"></image>
        <view class="music-infozhuangjunyao">
          <text class="music-namezhuangjunyao">{{music.name}}</text>
          <text class="music-singerzhuangjunyao">{{music.singer}}</text>
        </view>
        <text class="play-iconzhuangjunyao">▶️</text>
      </view>
    </view>
  </view>
</template>

<script>
export default {
  data() {
    return {
      searchKeywordzhuangjunyao: "",
      allMusicListzhuangjunyao: [
        {id: 1, name: "晴天", singer: "周杰伦", cover: "/static/qingtian.jpg"},
        {id: 2, name: "花海", singer: "周杰伦", cover: "/static/huahai.jpg"},
        {id: 3, name: "七里香", singer: "周杰伦", cover: "/static/qilixiang.jpg"},
        {id: 4, name: "告白气球", singer: "周杰伦", cover: "/static/gaobaiqiqiu.jpg"},
        {id: 5, name: "夜曲", singer: "周杰伦", cover: "/static/yequ.jpg"}
      ],
      filteredMusicListzhuangjunyao: []
    };
  },
  onLoad() {
    this.filteredMusicListzhuangjunyao = this.allMusicListzhuangjunyao;
  },
  methods: {
    filterMusicListzhuangjunyao() {
      const keyword = this.searchKeywordzhuangjunyao.toLowerCase().trim();
      if (!keyword) {
        this.filteredMusicListzhuangjunyao = this.allMusicListzhuangjunyao;
        return;
      }
      this.filteredMusicListzhuangjunyao = this.allMusicListzhuangjunyao.filter(music => 
        music.name.toLowerCase().includes(keyword) || music.singer.toLowerCase().includes(keyword)
      );
    },
    searchMusiczhuangjunyao() {
      this.filterMusicListzhuangjunyao();
      // 交互提示（Toast）
      uni.showToast({
        title: `找到${this.filteredMusicListzhuangjunyao.length}首歌曲`,
        icon: "success"
      });
    },
    goToMusicDetailzhuangjunyao(musicId) {
      uni.navigateTo({url: `/pages/musicDetailCIE23104/musicDetailCIE23104?id=${musicId}`});
    }
  }
};
</script>

<style scoped>
.music-list-containerzhuangjunyao {
  padding: 10rpx;
  background-color: #f5f5f5;
  min-height: 100vh;
}

.search-boxzhuangjunyao {
  display: flex; /* flex布局实现搜索框+按钮排列 */
  margin-bottom: 20rpx;
  background-color: #fff;
  padding: 10rpx;
  border-radius: 10rpx;
}
.search-inputzhuangjunyao {
  flex: 1;
  height: 70rpx;
  padding: 0 15rpx;
  border: 1px solid #eee;
  border-radius: 8rpx;
  font-size: 26rpx;
}
.search-btnzhuangjunyao {
  width: 120rpx;
  height: 70rpx;
  line-height: 70rpx;
  background-color: #2f54eb;
  color: #fff;
  border: none;
  border-radius: 8rpx;
  margin-left: 10rpx;
  font-size: 24rpx;
}

.music-listzhuangjunyao {
  background-color: #fff;
  border-radius: 10rpx;
  padding: 10rpx;
}
.music-itemzhuangjunyao {
  display: flex;
  align-items: center;
  padding: 15rpx 10rpx;
  border-bottom: 1px solid #eee;
}
.music-indexzhuangjunyao {
  font-size: 24rpx;
  color: #999;
  width: 40rpx;
  text-align: center;
}
.music-coverzhuangjunyao {
  width: 70rpx;
  height: 70rpx;
  border-radius: 8rpx;
  margin: 0 15rpx;
}
.music-infozhuangjunyao {
  flex: 1;
}
.music-namezhuangjunyao {
  font-size: 26rpx;
  font-weight: bold;
  display: block;
  margin-bottom: 5rpx;
}
.music-singerzhuangjunyao {
  font-size: 22rpx;
  color: #666;
  display: block;
}
.play-iconzhuangjunyao {
  font-size: 24rpx;
  color: #2f54eb;
}
</style>