<template>
  <view class="mv-list-containerzhuangjunyao">
    <!-- 搜索栏 -->
    <view class="search-barzhuangjunyao">
      <input type="text" placeholder="搜索MVCIE23104" class="search-inputzhuangjunyao" />
      <button class="search-btnzhuangjunyao">搜索</button>
    </view>

    <!-- MV列表（关联MP4文件） -->
    <view class="mv-item-listzhuangjunyao">
      <view class="mv-itemzhuangjunyao" v-for="(mv, index) in allMvListzhuangjunyao" :key="index" @click="toMvDetail(mv.id)">
        <image :src="mv.cover" class="mv-coverzhuangjunyao" mode="widthFix"></image>
        <view class="mv-infozhuangjunyao">
          <text class="mv-namezhuangjunyao">{{mv.name}}</text>
          <text class="mv-singerzhuangjunyao">{{mv.singer}}</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
export default {
  data() {
    return {
      // 给每个MV添加mp4字段，关联static里的MP4文件
      allMvListzhuangjunyao: [
        {id: 1, name: "晴天MV", singer: "周杰伦", cover: "/static/qingtian.jpg", mp4: "/static/qingtian.mp4"},
        {id: 2, name: "花海MV", singer: "周杰伦", cover: "/static/huahai.jpg", mp4: "/static/huahai.mp4"},
        {id: 3, name: "七里香MV", singer: "周杰伦", cover: "/static/qilixiang.jpg", mp4: "/static/qilixiang.mp4"},
        {id: 4, name: "告白气球MV", singer: "周杰伦", cover: "/static/gaobaiqiqiu.jpg", mp4: "/static/gaobaiqiqiu.mp4"},
        {id: 5, name: "夜曲MV", singer: "周杰伦", cover: "/static/yequ.jpg", mp4: "/static/yequ.mp4"}
      ]
    };
  },
  methods: {
    // 跳转到MV详情页时，携带MP4路径参数
    toMvDetail(mvId) {
      const currentMv = this.allMvListzhuangjunyao.find(mv => mv.id === mvId);
      uni.navigateTo({
        url: `/pages/mvDetailCIE23104/mvDetailCIE23104?id=${mvId}&mp4=${encodeURIComponent(currentMv.mp4)}`
      });
    }
  }
};
</script>

<style scoped>
.mv-list-containerzhuangjunyao {
  padding: 20rpx;
  background-color: #f5f5f5;
  min-height: 100vh;
}

.search-barzhuangjunyao {
  display: flex;
  margin-bottom: 20rpx;
}
.search-inputzhuangjunyao {
  flex: 1;
  height: 60rpx;
  border: 1px solid #eee;
  border-radius: 30rpx 0 0 30rpx;
  padding: 0 20rpx;
  background-color: #fff;
}
.search-btnzhuangjunyao {
  width: 120rpx;
  height: 60rpx;
  line-height: 60rpx;
  background-color: #2f54eb;
  color: #fff;
  border: none;
  border-radius: 0 30rpx 30rpx 0;
  font-size: 26rpx;
}

.mv-item-listzhuangjunyao {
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
  height: 200rpx;
  border-radius: 8rpx;
  object-fit: cover;
}
.mv-infozhuangjunyao {
  margin-top: 10rpx;
}
.mv-namezhuangjunyao {
  font-size: 26rpx;
  color: #333;
}
.mv-singerzhuangjunyao {
  font-size: 22rpx;
  color: #666;
}
</style>