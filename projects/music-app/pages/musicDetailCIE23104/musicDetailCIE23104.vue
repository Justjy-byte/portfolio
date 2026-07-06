<template>
  <view class="music-detail-containerzhuangjunyao">
    <!-- 封面 -->
    <view class="music-cover-boxzhuangjunyao">
      <image :src="currentMusiczhuangjunyao.cover" class="music-coverzhuangjunyao"></image>
    </view>
    <!-- 歌曲信息 -->
    <view class="music-infozhuangjunyao">
      <text class="music-namezhuangjunyao">{{currentMusiczhuangjunyao.name}}</text>
      <text class="music-singerzhuangjunyao">{{currentMusiczhuangjunyao.singer}}</text>
    </view>
    <!-- 播放控制 -->
    <view class="play-controlzhuangjunyao">
      <button class="control-btnzhuangjunyao" @click="prevMusiczhuangjunyao">⏮️</button>
      <button class="play-btnzhuangjunyao" @click="togglePlayzhuangjunyao">{{isPlayingzhuangjunyao ? '⏸️' : '▶️'}}</button>
      <button class="control-btnzhuangjunyao" @click="nextMusiczhuangjunyao">⏭️</button>
    </view>
    <!-- 进度条 -->
    <view class="progress-barzhuangjunyao">
      <slider :value="progresszhuangjunyao" @change="changeProgresszhuangjunyao" activeColor="#2f54eb" backgroundColor="#eee"/>
      <view class="progress-textzhuangjunyao">
        <text>{{formatTimezhuangjunyao(currentTimezhuangjunyao)}}</text>
        <text>{{formatTimezhuangjunyao(totalTimezhuangjunyao)}}</text>
      </view>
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
      currentMusiczhuangjunyao: {},
      musicListzhuangjunyao: [
        {id: 1, name: "晴天", singer: "周杰伦", cover: "/static/qingtian.jpg", audio: "/static/qingtian.mp3", duration: 231},
        {id: 2, name: "花海", singer: "周杰伦", cover: "/static/huahai.jpg", audio: "/static/huahai.mp3", duration: 247},
        {id: 3, name: "七里香", singer: "周杰伦", cover: "/static/qilixiang.jpg", audio: "/static/qilixiang.mp3", duration: 281},
        {id: 4, name: "告白气球", singer: "周杰伦", cover: "/static/gaobaiqiqiu.jpg", audio: "/static/gaobaiqiqiu.mp3", duration: 213},
        {id: 5, name: "夜曲", singer: "周杰伦", cover: "/static/yequ.jpg", audio: "/static/yequ.mp3", duration: 237}
      ],
      currentIndexzhuangjunyao: 0,
      isPlayingzhuangjunyao: false,
      progresszhuangjunyao: 0,
      currentTimezhuangjunyao: 0,
      totalTimezhuangjunyao: 0,
      isCollectedzhuangjunyao: false,
      playTimerzhuangjunyao: null,
      innerAudioContext: null // 改用InnerAudioContext（解决依赖错误）
    };
  },
  onLoad(options) {
    // 初始化音频上下文
    this.innerAudioContext = uni.createInnerAudioContext();
    // 监听音频结束事件
    this.innerAudioContext.onEnded(() => {
      this.nextMusiczhuangjunyao();
    });
    // 监听音频时长变化（自动获取实际时长）
    this.innerAudioContext.onCanplay(() => {
      this.totalTimezhuangjunyao = Math.floor(this.innerAudioContext.duration);
    });

    // 匹配当前歌曲
    const musicId = parseInt(options.id);
    this.currentIndexzhuangjunyao = this.musicListzhuangjunyao.findIndex(m => m.id === musicId);
    this.currentIndexzhuangjunyao = this.currentIndexzhuangjunyao >= 0 ? this.currentIndexzhuangjunyao : 0;
    this.currentMusiczhuangjunyao = this.musicListzhuangjunyao[this.currentIndexzhuangjunyao];
    // 绑定当前歌曲音频
    this.innerAudioContext.src = this.currentMusiczhuangjunyao.audio;

    // 读取收藏状态
    const collectedList = uni.getStorageSync('collectedMusicCIE23104') || [];
    this.isCollectedzhuangjunyao = collectedList.includes(musicId);
  },
  methods: {
    togglePlayzhuangjunyao() {
      if (this.isPlayingzhuangjunyao) {
        this.innerAudioContext.pause();
        clearInterval(this.playTimerzhuangjunyao);
      } else {
        this.innerAudioContext.play();
        // 启动进度计时
        this.playTimerzhuangjunyao = setInterval(() => {
          this.currentTimezhuangjunyao = Math.floor(this.innerAudioContext.currentTime);
          this.progresszhuangjunyao = (this.currentTimezhuangjunyao / this.totalTimezhuangjunyao) * 100;
          if (this.currentTimezhuangjunyao >= this.totalTimezhuangjunyao) {
            this.nextMusiczhuangjunyao();
          }
        }, 1000);
      }
      this.isPlayingzhuangjunyao = !this.isPlayingzhuangjunyao;
      uni.showToast({
        title: this.isPlayingzhuangjunyao ? '开始播放' : '暂停播放',
        icon: 'none',
        duration: 1000
      });
    },
    prevMusiczhuangjunyao() {
      this.innerAudioContext.pause();
      clearInterval(this.playTimerzhuangjunyao);
      // 循环切换上一首
      this.currentIndexzhuangjunyao = (this.currentIndexzhuangjunyao - 1 + this.musicListzhuangjunyao.length) % this.musicListzhuangjunyao.length;
      this.currentMusiczhuangjunyao = this.musicListzhuangjunyao[this.currentIndexzhuangjunyao];
      // 重置音频
      this.innerAudioContext.src = this.currentMusiczhuangjunyao.audio;
      this.resetPlayStatuszhuangjunyao();
    },
    nextMusiczhuangjunyao() {
      this.innerAudioContext.pause();
      clearInterval(this.playTimerzhuangjunyao);
      // 循环切换下一首
      this.currentIndexzhuangjunyao = (this.currentIndexzhuangjunyao + 1) % this.musicListzhuangjunyao.length;
      this.currentMusiczhuangjunyao = this.musicListzhuangjunyao[this.currentIndexzhuangjunyao];
      // 重置音频
      this.innerAudioContext.src = this.currentMusiczhuangjunyao.audio;
      this.resetPlayStatuszhuangjunyao();
    },
    resetPlayStatuszhuangjunyao() {
      this.currentTimezhuangjunyao = 0;
      this.progresszhuangjunyao = 0;
      this.isPlayingzhuangjunyao = false;
      this.togglePlayzhuangjunyao();
    },
    changeProgresszhuangjunyao(e) {
      const newProgress = e.detail.value;
      this.progresszhuangjunyao = newProgress;
      this.currentTimezhuangjunyao = (newProgress / 100) * this.totalTimezhuangjunyao;
      this.innerAudioContext.seek(this.currentTimezhuangjunyao);
    },
    formatTimezhuangjunyao(seconds) {
      const min = Math.floor(seconds / 60);
      const sec = Math.floor(seconds % 60);
      return `${min.toString().padStart(2, '0')}:${sec.toString().padStart(2, '0')}`;
    },
    toggleCollectzhuangjunyao() {
      this.isCollectedzhuangjunyao = !this.isCollectedzhuangjunyao;
      let collectedList = uni.getStorageSync('collectedMusicCIE23104') || [];
      if (this.isCollectedzhuangjunyao) {
        collectedList.push(this.currentMusiczhuangjunyao.id);
        uni.showToast({title: '收藏成功', icon: 'success', duration: 1000});
      } else {
        collectedList = collectedList.filter(id => id !== this.currentMusiczhuangjunyao.id);
        uni.showToast({title: '取消收藏', icon: 'none', duration: 1000});
      }
      uni.setStorageSync('collectedMusicCIE23104', collectedList);
    }
  },
  onUnload() {
    // 页面卸载时销毁音频上下文
    this.innerAudioContext.destroy();
    clearInterval(this.playTimerzhuangjunyao);
  }
};
</script>

<style scoped>
/* 全局容器 */
.music-detail-containerzhuangjunyao {
  padding: 20rpx;
  background-color: #f5f5f5;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
}

/* 封面样式 */
.music-cover-boxzhuangjunyao {
  margin: 50rpx 0;
}
.music-coverzhuangjunyao {
  width: 300rpx;
  height: 300rpx;
  border-radius: 50%;
  box-shadow: 0 0 30rpx rgba(47,84,235,0.3);
  object-fit: cover;
}

/* 歌曲信息 */
.music-infozhuangjunyao {
  text-align: center;
  margin-bottom: 30rpx;
  width: 100%;
}
.music-namezhuangjunyao {
  font-size: 32rpx;
  font-weight: bold;
  display: block;
  margin-bottom: 10rpx;
  color: #333;
}
.music-singerzhuangjunyao {
  font-size: 26rpx;
  color: #666;
  display: block;
}

/* 播放控制按钮 */
.play-controlzhuangjunyao {
  display: flex;
  justify-content: space-around;
  width: 80%;
  margin-bottom: 40rpx;
}
.control-btnzhuangjunyao {
  font-size: 40rpx;
  background: none;
  border: none;
  color: #333;
}
.play-btnzhuangjunyao {
  font-size: 60rpx;
  background: none;
  border: none;
  color: #2f54eb;
}

/* 进度条 */
.progress-barzhuangjunyao {
  width: 90%;
  margin-bottom: 20rpx;
}
.progress-textzhuangjunyao {
  display: flex;
  justify-content: space-between;
  font-size: 22rpx;
  color: #666;
  margin-top: 10rpx;
}

/* 收藏按钮 */
.collect-btnzhuangjunyao {
  width: 200rpx;
  height: 70rpx;
  line-height: 70rpx;
  background-color: #2f54eb;
  color: #fff;
  border: none;
  border-radius: 35rpx;
  font-size: 26rpx;
  margin-top: 30rpx;
}
.collectedzhuangjunyao {
  background-color: #999;
  color: #fff;
}
</style>