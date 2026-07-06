<template>
  <view class="mv-detail-containerzhuangjunyao">
    <!-- 视频播放组件（播放对应MP4） -->
    <video 
      :src="mvMp4Url" 
      class="mv-playerzhuangjunyao" 
      controls 
      autoplay
      style="width: 100%;"
    ></video>

    <!-- MV信息 -->
    <view class="mv-infozhuangjunyao">
      <text class="mv-namezhuangjunyao">{{currentMvzhuangjunyao.name}}</text>
      <text class="mv-singerzhuangjunyao">{{currentMvzhuangjunyao.singer}}</text>
    </view>

    <!-- 收藏按钮 -->
    <button class="collect-btnzhuangjunyao" :class="{collectedzhuangjunyao: isCollectedzhuangjunyao}" @click="toggleCollectzhuangjunyao">
      {{isCollectedzhuangjunyao ? '已收藏' : '收藏'}}
    </button>
  </view>
</template>

<script>
export default {
  data() {
    return {
      currentMvzhuangjunyao: {},
      mvMp4Url: "", // 存储MP4文件路径
      isCollectedzhuangjunyao: false,
      // MV数据（与列表页一致，用于匹配ID）
      mvListzhuangjunyao: [
        {id: 1, name: "晴天MV", singer: "周杰伦", cover: "/static/qingtian.jpg"},
        {id: 2, name: "花海MV", singer: "周杰伦", cover: "/static/huahai.jpg"},
        {id: 3, name: "七里香MV", singer: "周杰伦", cover: "/static/qilixiang.jpg"},
        {id: 4, name: "告白气球MV", singer: "周杰伦", cover: "/static/gaobaiqiqiu.jpg"},
        {id: 5, name: "夜曲MV", singer: "周杰伦", cover: "/static/yequ.jpg"}
      ]
    };
  },
  onLoad(options) {
    const mvId = parseInt(options.id);
    // 获取传递的MP4路径（解码）
    this.mvMp4Url = decodeURIComponent(options.mp4);
    // 匹配当前MV信息
    this.currentMvzhuangjunyao = this.mvListzhuangjunyao.find(mv => mv.id === mvId) || this.mvListzhuangjunyao[0];
    
    // 读取收藏状态
    const collectedList = uni.getStorageSync('collectedMvCIE23104') || [];
    this.isCollectedzhuangjunyao = collectedList.includes(mvId);
  },
  methods: {
    toggleCollectzhuangjunyao() {
      this.isCollectedzhuangjunyao = !this.isCollectedzhuangjunyao;
      let collectedList = uni.getStorageSync('collectedMvCIE23104') || [];
      
      if (this.isCollectedzhuangjunyao) {
        collectedList.push(this.currentMvzhuangjunyao.id);
        uni.showToast({title: '收藏成功', icon: 'success', duration: 1000});
      } else {
        collectedList = collectedList.filter(id => id !== this.currentMvzhuangjunyao.id);
        uni.showToast({title: '取消收藏', icon: 'none', duration: 1000});
      }
      
      uni.setStorageSync('collectedMvCIE23104', collectedList);
    }
  }
};
</script>

<style scoped>
.mv-detail-containerzhuangjunyao {
  padding: 20rpx;
  background-color: #f5f5f5;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.mv-playerzhuangjunyao {
  border-radius: 10rpx;
  margin-bottom: 20rpx;
}

.mv-infozhuangjunyao {
  text-align: center;
  margin-bottom: 30rpx;
  width: 100%;
}
.mv-namezhuangjunyao {
  font-size: 32rpx;
  font-weight: bold;
  color: #333;
  display: block;
  margin-bottom: 10rpx;
}
.mv-singerzhuangjunyao {
  font-size: 26rpx;
  color: #666;
  display: block;
}

.collect-btnzhuangjunyao {
  width: 200rpx;
  height: 70rpx;
  line-height: 70rpx;
  background-color: #2f54eb;
  color: #fff;
  border: none;
  border-radius: 35rpx;
  font-size: 26rpx;
}
.collectedzhuangjunyao {
  background-color: #999;
  color: #fff;
}
</style>