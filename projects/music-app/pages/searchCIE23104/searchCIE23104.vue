<template>
  <view class="search-containerzhuangjunyao">
    <!-- 搜索框（表单输入，满足表单处理要求） -->
    <view class="search-boxzhuangjunyao">
      <input 
        v-model="searchKeywordzhuangjunyao" 
        placeholder="搜索歌曲/MVCIE23104" 
        class="search-inputzhuangjunyao"
        @input="handleInputzhuangjunyao"
      />
      <button class="search-btnzhuangjunyao" @click="searchAllzhuangjunyao">搜索</button>
    </view>

    <!-- 结果分类tab（flex布局） -->
    <view class="tab-barzhuangjunyao">
      <text 
        class="tab-itemzhuangjunyao" 
        :class="{activezhuangjunyao: activeTabzhuangjunyao === 'music'}" 
        @click="switchTabzhuangjunyao('music')"
      >
        歌曲
      </text>
      <text 
        class="tab-itemzhuangjunyao" 
        :class="{activezhuangjunyao: activeTabzhuangjunyao === 'mv'}" 
        @click="switchTabzhuangjunyao('mv')"
      >
        MV
      </text>
    </view>

    <!-- 歌曲搜索结果列表 -->
    <view v-if="activeTabzhuangjunyao === 'music'" class="result-listzhuangjunyao">
      <view 
        class="result-itemzhuangjunyao" 
        v-for="(music, index) in musicResultzhuangjunyao" 
        :key="index" 
        @click="goToMusicDetailzhuangjunyao(music.id)"
      >
        <image :src="music.cover" class="result-coverzhuangjunyao"></image>
        <view class="result-infozhuangjunyao">
          <text class="result-namezhuangjunyao">{{music.name}}</text>
          <text class="result-singerzhuangjunyao">{{music.singer}}</text>
        </view>
        <text class="play-iconzhuangjunyao">▶️</text>
      </view>
    </view>

    <!-- MV搜索结果列表 -->
    <view v-if="activeTabzhuangjunyao === 'mv'" class="result-listzhuangjunyao">
      <view 
        class="result-itemzhuangjunyao" 
        v-for="(mv, index) in mvResultzhuangjunyao" 
        :key="index" 
        @click="goToMvDetailzhuangjunyao(mv.id)"
      >
        <image :src="mv.cover" class="result-coverzhuangjunyao"></image>
        <view class="result-infozhuangjunyao">
          <text class="result-namezhuangjunyao">{{mv.name}}</text>
          <text class="result-singerzhuangjunyao">{{mv.singer}}</text>
        </view>
        <text class="play-iconzhuangjunyao">▶️</text>
      </view>
    </view>

    <!-- 无结果提示 -->
    <view 
      v-if="(musicResultzhuangjunyao.length === 0 && activeTabzhuangjunyao === 'music' && hasSearchedzhuangjunyao) || 
            (mvResultzhuangjunyao.length === 0 && activeTabzhuangjunyao === 'mv' && hasSearchedzhuangjunyao)" 
      class="empty-tipzhuangjunyao"
    >
      <text>暂无搜索结果CIE23104</text>
    </view>
  </view>
</template>

<script>
export default {
  data() {
    return {
      // 命名规范：变量含姓名+学号
      searchKeywordzhuangjunyao: "",
      activeTabzhuangjunyao: "music", // 默认选中歌曲标签
      musicResultzhuangjunyao: [],    // 歌曲搜索结果
      mvResultzhuangjunyao: [],       // MV搜索结果
      hasSearchedzhuangjunyao: false, // 是否执行过搜索
      // 模拟数据源
      allMusiczhuangjunyao: [
        {id: 1, name: "晴天", singer: "周杰伦", cover: "/static/qingtian.jpg"},
        {id: 2, name: "花海", singer: "周杰伦", cover: "/static/huahai.jpg"},
        {id: 3, name: "七里香", singer: "周杰伦", cover: "/static/qilixiang.jpg"},
        {id: 4, name: "告白气球", singer: "周杰伦", cover: "/static/gaobaiqiqiu.jpg"},
        {id: 5, name: "夜曲", singer: "周杰伦", cover: "/static/yequ.jpg"}
      ],
      allMvzhuangjunyao: [
        {id: 1, name: "晴天MV", singer: "周杰伦", cover: "/static/qingtian.jpg"},
        {id: 2, name: "花海MV", singer: "周杰伦", cover: "/static/huahai.jpg"},
        {id: 3, name: "七里香MV", singer: "周杰伦", cover: "/static/qilixiang.jpg"},
        {id: 4, name: "告白气球MV", singer: "周杰伦", cover: "/static/gaobaiqiqiu.jpg"}
      ]
    };
  },
  methods: {
    // 输入实时过滤（可选优化）
    handleInputzhuangjunyao() {
      if (this.searchKeywordzhuangjunyao.trim() === "") {
        this.musicResultzhuangjunyao = [];
        this.mvResultzhuangjunyao = [];
        this.hasSearchedzhuangjunyao = false;
      }
    },
    // 执行搜索（核心方法）
    searchAllzhuangjunyao() {
      const keyword = this.searchKeywordzhuangjunyao.toLowerCase().trim();
      // 表单验证：空值提示
      if (!keyword) {
        uni.showToast({
          title: "请输入搜索关键词CIE23104",
          icon: "none",
          duration: 2000
        });
        return;
      }
      
      // 过滤歌曲结果
      this.musicResultzhuangjunyao = this.allMusiczhuangjunyao.filter(music => 
        music.name.toLowerCase().includes(keyword) || music.singer.toLowerCase().includes(keyword)
      );
      // 过滤MV结果
      this.mvResultzhuangjunyao = this.allMvzhuangjunyao.filter(mv => 
        mv.name.toLowerCase().includes(keyword) || mv.singer.toLowerCase().includes(keyword)
      );
      
      this.hasSearchedzhuangjunyao = true;
      // 交互提示：搜索结果数量
      uni.showToast({
        title: `找到${this.activeTabzhuangjunyao === 'music' ? this.musicResultzhuangjunyao.length : this.mvResultzhuangjunyao.length}条结果`,
        icon: "success",
        duration: 1500
      });
    },
    // 切换标签页
    switchTabzhuangjunyao(tab) {
      this.activeTabzhuangjunyao = tab;
    },
    // 跳转到歌曲详情页
    goToMusicDetailzhuangjunyao(musicId) {
      uni.navigateTo({
        url: `/pages/musicDetailCIE23104/musicDetailCIE23104?id=${musicId}`
      });
    },
    // 跳转到MV详情页
    goToMvDetailzhuangjunyao(mvId) {
      uni.navigateTo({
        url: `/pages/mvDetailCIE23104/mvDetailCIE23104?id=${mvId}`
      });
    }
  }
};
</script>

<style scoped>
/* 全局容器 */
.search-containerzhuangjunyao {
  padding: 10rpx;
  background-color: #f5f5f5;
  min-height: 100vh;
}

/* 搜索框（flex布局） */
.search-boxzhuangjunyao {
  display: flex;
  align-items: center;
  background-color: #fff;
  padding: 10rpx;
  border-radius: 10rpx;
  margin-bottom: 20rpx;
}
.search-inputzhuangjunyao {
  flex: 1;
  height: 70rpx;
  padding: 0 15rpx;
  border: 1px solid #eee;
  border-radius: 8rpx;
  font-size: 26rpx;
  box-sizing: border-box;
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

/* 标签栏（flex布局） */
.tab-barzhuangjunyao {
  display: flex;
  background-color: #fff;
  border-radius: 10rpx;
  margin-bottom: 20rpx;
}
.tab-itemzhuangjunyao {
  flex: 1;
  text-align: center;
  padding: 20rpx 0;
  font-size: 26rpx;
  color: #333;
}
.activezhuangjunyao {
  color: #2f54eb;
  font-weight: bold;
  border-bottom: 4rpx solid #2f54eb;
}

/* 结果列表 */
.result-listzhuangjunyao {
  background-color: #fff;
  border-radius: 10rpx;
  padding: 10rpx;
}
.result-itemzhuangjunyao {
  display: flex;
  align-items: center;
  padding: 15rpx 10rpx;
  border-bottom: 1px solid #eee;
}
.result-coverzhuangjunyao {
  width: 70rpx;
  height: 70rpx;
  border-radius: 8rpx;
  margin-right: 15rpx;
}
.result-infozhuangjunyao {
  flex: 1;
}
.result-namezhuangjunyao {
  font-size: 26rpx;
  font-weight: bold;
  display: block;
  margin-bottom: 5rpx;
}
.result-singerzhuangjunyao {
  font-size: 22rpx;
  color: #666;
  display: block;
}
.play-iconzhuangjunyao {
  font-size: 24rpx;
  color: #2f54eb;
}

/* 无结果提示 */
.empty-tipzhuangjunyao {
  text-align: center;
  padding: 50rpx 0;
  font-size: 26rpx;
  color: #999;
  background-color: #fff;
  border-radius: 10rpx;
}
</style>