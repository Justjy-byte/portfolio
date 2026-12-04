// 全局播放器：整个 App 共用一个音频实例。
//
// 原项目的问题：每个详情页自己 new 一个 InnerAudioContext，
// 离开页面时 onUnload 里 destroy 掉，所以切回列表歌就停了，
// 而且 totalTime 初始是 0，进度 = currentTime / 0 会算出 NaN。
//
// 这里的做法：音频实例只创建一次，存在模块里（单例），页面切换不销毁；
// 播放状态放在 reactive 的 store 里，所有页面和底部播放条都读同一份状态。

import { reactive } from 'vue'
import { TRACKS } from './data.js'

export const player = reactive({
  current: null,      // 当前歌曲对象
  playlist: TRACKS,   // 当前播放列表
  index: -1,
  playing: false,
  currentTime: 0,
  duration: 0,
  mode: 'loop'        // loop：列表循环 | single：单曲循环
})

let audio = null
let timer = null

function getAudio() {
  if (audio) return audio
  audio = uni.createInnerAudioContext()
  audio.onCanplay(() => {
    // 只有拿到真实时长才写，避免除以 0
    if (audio.duration && isFinite(audio.duration) && audio.duration > 0) {
      player.duration = Math.floor(audio.duration)
    }
  })
  audio.onEnded(() => {
    if (player.mode === 'single') {
      audio.seek(0)
      audio.play()
    } else {
      next()
    }
  })
  audio.onError(() => {
    player.playing = false
    uni.showToast({ title: '音频加载失败，请检查网络', icon: 'none' })
  })
  return audio
}

function startTimer() {
  stopTimer()
  timer = setInterval(() => {
    if (!audio) return
    const t = Math.floor(audio.currentTime || 0)
    player.currentTime = t
    if (player.duration > 0 && t >= player.duration) {
      // 兜底：个别平台不触发 onEnded 时也切下一首
      if (player.mode !== 'single') next()
    }
  }, 500)
}

function stopTimer() {
  if (timer) {
    clearInterval(timer)
    timer = null
  }
}

export function playTrack(track, list) {
  if (list && list.length) player.playlist = list
  const idx = player.playlist.findIndex(t => t.id === track.id)
  player.index = idx === -1 ? 0 : idx
  player.current = player.playlist[player.index]
  player.currentTime = 0
  player.duration = 0
  const a = getAudio()
  a.src = player.current.audio
  a.play()
  player.playing = true
  startTimer()
}

export function togglePlay() {
  if (!player.current) {
    playTrack(player.playlist[0], player.playlist)
    return
  }
  const a = getAudio()
  if (player.playing) {
    a.pause()
    player.playing = false
    stopTimer()
  } else {
    a.play()
    player.playing = true
    startTimer()
  }
}

export function playNext() {
  next()
}

export function playPrev() {
  if (!player.playlist.length) return
  const i = (player.index - 1 + player.playlist.length) % player.playlist.length
  playTrack(player.playlist[i], player.playlist)
}

function next() {
  if (!player.playlist.length) return
  const i = (player.index + 1) % player.playlist.length
  playTrack(player.playlist[i], player.playlist)
}

export function seekTo(seconds) {
  const a = getAudio()
  if (!player.current || !player.duration) return
  const s = Math.max(0, Math.min(seconds, player.duration))
  try {
    a.seek(s)
  } catch (e) {}
  player.currentTime = Math.floor(s)
}

export function toggleMode() {
  player.mode = player.mode === 'loop' ? 'single' : 'loop'
  uni.showToast({
    title: player.mode === 'loop' ? '列表循环' : '单曲循环',
    icon: 'none'
  })
}

// 页面卸载时不要调用：音频实例是全局的，App 退出时系统自动回收。
// 如需彻底停止（例如退出登录），调用 stopAll。
export function stopAll() {
  if (audio) {
    try { audio.stop() } catch (e) {}
  }
  stopTimer()
  player.playing = false
  player.currentTime = 0
}
