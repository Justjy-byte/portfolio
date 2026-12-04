// 演示数据：单一数据源，所有页面都从这里取，不要再各写一份。
// 音频：SoundHelix 免费演示曲目（T. Schurger 提供作演示用途）
//   https://www.soundhelix.com/examples/mp3/SoundHelix-Song-N.mp3
// 视频：Blender 开源电影（CC-BY）及 test-videos.co.uk 提供的 10 秒演示片段
//   Big Buck Bunny / Sintel / Jellyfish
// 这里没有任何商业歌曲。想换成自己的歌：把 audio 换成自己的文件，
// 把 cover 换成 /static/xxx.jpg，并在 static/ 目录放入对应文件即可。

export const TRACKS = [
  { id: 1, title: 'SoundHelix 演示 01', artist: 'SoundHelix', album: '演示曲目', audio: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3', colors: ['#7c5cff', '#3ecf8e'], tag: '轻快' },
  { id: 2, title: 'SoundHelix 演示 02', artist: 'SoundHelix', album: '演示曲目', audio: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3', colors: ['#ff6b81', '#ffb347'], tag: '流行' },
  { id: 3, title: 'SoundHelix 演示 03', artist: 'SoundHelix', album: '演示曲目', audio: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-3.mp3', colors: ['#3ecf8e', '#2f54eb'], tag: '舒缓' },
  { id: 4, title: 'SoundHelix 演示 04', artist: 'SoundHelix', album: '演示曲目', audio: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-4.mp3', colors: ['#6bcbff', '#7c5cff'], tag: '电子' },
  { id: 5, title: 'SoundHelix 演示 05', artist: 'SoundHelix', album: '演示曲目', audio: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-5.mp3', colors: ['#ffb347', '#ff6b81'], tag: '轻快' },
  { id: 6, title: 'SoundHelix 演示 06', artist: 'SoundHelix', album: '演示曲目', audio: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-6.mp3', colors: ['#2f54eb', '#6bcbff'], tag: '流行' },
  { id: 7, title: 'SoundHelix 演示 07', artist: 'SoundHelix', album: '演示曲目', audio: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-7.mp3', colors: ['#3ecf8e', '#ffb347'], tag: '舒缓' },
  { id: 8, title: 'SoundHelix 演示 08', artist: 'SoundHelix', album: '演示曲目', audio: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-8.mp3', colors: ['#7c5cff', '#ff6b81'], tag: '电子' }
]

export const MVS = [
  { id: 1, title: 'Big Buck Bunny', artist: 'Blender Foundation', video: 'https://test-videos.co.uk/vids/bigbuckbunny/mp4/h264/720/Big_Buck_Bunny_720_10s_1MB.mp4', colors: ['#3ecf8e', '#2f54eb'], durationText: '10 秒演示片段', note: 'Blender 开源电影 CC-BY' },
  { id: 2, title: 'Sintel', artist: 'Blender Foundation', video: 'https://test-videos.co.uk/vids/sintel/mp4/h264/720/Sintel_720_10s_1MB.mp4', colors: ['#ff6b81', '#7c5cff'], durationText: '10 秒演示片段', note: 'Blender 开源电影 CC-BY' },
  { id: 3, title: 'Jellyfish', artist: 'test-videos.co.uk', video: 'https://test-videos.co.uk/vids/jellyfish/mp4/h264/720/Jellyfish_720_10s_1MB.mp4', colors: ['#6bcbff', '#3ecf8e'], durationText: '10 秒演示片段', note: '演示片段' },
  { id: 4, title: 'Big Buck Bunny · 高清', artist: 'Blender Foundation', video: 'https://test-videos.co.uk/vids/bigbuckbunny/mp4/h264/1080/Big_Buck_Bunny_1080_10s_1MB.mp4', colors: ['#ffb347', '#ff6b81'], durationText: '10 秒演示片段', note: 'Blender 开源电影 CC-BY' },
  { id: 5, title: 'Sintel · 高清', artist: 'Blender Foundation', video: 'https://test-videos.co.uk/vids/sintel/mp4/h264/1080/Sintel_1080_10s_1MB.mp4', colors: ['#2f54eb', '#ff6b81'], durationText: '10 秒演示片段', note: 'Blender 开源电影 CC-BY' }
]

export function getTrack(id) {
  return TRACKS.find(t => t.id === Number(id)) || TRACKS[0]
}

export function getMv(id) {
  return MVS.find(m => m.id === Number(id)) || MVS[0]
}

export function formatTime(seconds) {
  if (!seconds || isNaN(seconds) || seconds <= 0) return '00:00'
  const s = Math.floor(seconds)
  const m = Math.floor(s / 60)
  const r = s % 60
  return String(m).padStart(2, '0') + ':' + String(r).padStart(2, '0')
}
