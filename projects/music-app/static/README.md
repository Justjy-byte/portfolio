# static / 目录说明

本目录目前是空的——v2 不再依赖任何本地图片/音频文件：

- 歌曲封面：代码里用 CSS 渐变 + 首字渲染，不需要图片文件
- 音频：SoundHelix 免费演示音频（在线地址，见 common/data.js）
- MV：Blender 开源电影演示片段（在线地址，见 common/data.js）

想换成自己的内容时，把文件放进这里，例如：

```
static/
  covers/
    my-song-1.jpg     # 封面图
  audio/
    my-song-1.mp3     # 自己的音频（需有版权或自己录制）
  video/
    my-mv-1.mp4       # 自己的 MV
```

然后在 common/data.js 里把对应条目的 `audio` / `video` 改成
`/static/audio/my-song-1.mp3` 这种本地路径，并把 `cover` 字段换成图片路径，
再把页面里用渐变色块的地方换成 `<image :src="...">` 即可。

注意：不要把从网上下载的商业歌曲（例如周杰伦的歌）放进仓库公开发布，
那是侵权行为，面试展示也不要用。
