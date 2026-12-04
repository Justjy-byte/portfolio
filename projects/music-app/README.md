# 音乐播放器 v2（改进版）

基于原项目 `Justjy-byte/portfolio` 的 `projects/music-app/` 重建的 UniApp（Vue 3）跨平台音乐 MV 播放器。原项目是课程作业赶出来的，这一版把“能跑起来、能看、能用”补齐了。

## 原项目实际存在的问题（都核对过代码，不是猜的）

1. **静态文件根本不在仓库里**：所有歌曲封面 `/static/*.jpg`、音频 `/static/*.mp3`、MV `/static/*.mp4` 都没有提交，`static/` 目录不存在。打开后封面全是裂图，点播放没声音，MV 播不出来。
2. **歌曲是周杰伦的 5 首商业歌曲**（晴天、花海、七里香、告白气球、夜曲），没有版权，不能公开用、不能发给别人听。
3. **数据到处复制**：同一份歌单在首页、列表页、详情页、搜索页各写一份，数量还对不上（搜索页 MV 只有 4 个，列表页有 5 个）。
4. **切页面歌就停**：详情页自己创建音频实例，离开页面时销毁；没有全局播放器，列表页也没有迷你播放条。
5. **进度条会算出 NaN**：总时长初始是 0，进度 = 当前时间 / 0；音频文件不存在时拿不到时长，进度条一直是错的。
6. **MV 列表的搜索框是摆设**：输入框没有绑定数据，按钮没有点击事件；搜索页跳 MV 详情时没传视频地址，详情页 `decodeURIComponent(undefined)` 得到 `"undefined"`，视频必然失败。
7. **收藏了也看不到**：收藏只写进本地存储，没有任何页面展示收藏列表。
8. **没有 package.json**，README 里写的 `npm install` 实际什么都装不了；学生学号 CIE23104 写进了每个页面标题、类名、提示语和应用名。
9. **旧 README 写错了技术栈**：原 README 只写“UniApp (Vue 3)”，没提运行方式，也没说明数据来源。

## 这一版改了什么

- **数据只有一份**：`common/data.js` 是唯一数据源，8 首演示歌曲 + 5 个演示 MV。
- **换成免费演示素材**：音频是 SoundHelix 免费样例（`soundhelix.com`，已验证 200 可用），MV 是 Blender 开源电影 Big Buck Bunny / Sintel / Jellyfish 的 10 秒演示片段（`test-videos.co.uk`，已验证 200 可用）。封面用 CSS 渐变 + 首字，不依赖图片文件。
- **全局播放器**：`common/player.js` 里音频实例只创建一次，存在模块里，切换页面不销毁、不停止；底部有全局播放条（`components/PlayerBar.vue`），首页、歌曲、MV、收藏、搜索页都能看到当前播放和进度。
- **播放功能补齐**：播放/暂停、上一首/下一首、进度条拖动 seek、列表循环 / 单曲循环、播放列表、收藏（本地存储，可在“收藏”页查看和取消）。
- **搜索真的能用**：歌曲和 MV 一起搜，支持搜索历史（最多 8 条），MV 列表的搜索框也修好了。
- **MV 详情不再传视频地址**：只传 `id`，详情页自己从 `common/data.js` 查，修掉 `decodeURIComponent(undefined)` 的 bug。
- **进度条修掉除零问题**：只有拿到真实时长才计算进度，拿不到就显示 `00:00`，不会出现 NaN。
- **界面统一成深色音乐播放器风格**：深底 + 紫色主色，页名和类名去掉学号后缀，页面改成 `index / music-list / music-detail / mv-list / mv-detail / search / favorites`。
- **补齐工程文件**：`package.json`、`vite.config.js`、`.gitignore`，`manifest.json` 清理了无用的相机等权限，微信小程序 appid 留空待填。

## 怎么运行

### 推荐：HBuilderX（和原项目一样）

1. 打开 HBuilderX，文件 → 导入 → 从本地目录导入，选择本目录 `music-app-v2`
2. 运行 → 运行到浏览器 → Chrome，即可在浏览器里试（H5 预览）
3. 运行到手机模拟器 / 真机，或运行到小程序模拟器 → 微信开发者工具

### 命令行（需要先装好依赖）

```bash
npm install
npm run dev:h5        # H5 预览
npm run dev:mp-weixin # 微信小程序
npm run build:h5      # 打包 H5
```

注意：命令行方式要求本机 Node 版本与 HBuilderX 内置的 uni-app 编译器版本匹配，版本对不上会报错；优先用 HBuilderX。

### 微信小程序

1. `manifest.json` 里 `mp-weixin.appid` 填你自己的小程序 appid
2. 在微信公众平台把 `www.soundhelix.com` 和 `test-videos.co.uk` 加到 request / media 合法域名里，否则真机上音视频播不出来（H5 预览不受此限制）

## 还需要你自己做的事

1. **换成自己的歌**：见 `static/README.md`，把自己的音频/封面放进 `static/`，在 `common/data.js` 里改地址。不要用网上下载的商业歌曲。
2. **微信 appid 和合法域名**：见上节。
3. **锁屏/后台播放**：当前用 `InnerAudioContext` 单例实现，切后台后在小程序里会停；如需锁屏继续播，改用 `uni.getBackgroundAudioManager()`（`common/player.js` 里标注了升级点）。

## 目录结构

```
music-app-v2/
├── App.vue / main.js / pages.json / manifest.json
├── package.json / vite.config.js / .gitignore
├── common/
│   ├── data.js       # 唯一数据源：演示歌曲 + MV
│   ├── player.js     # 全局播放器（单例音频实例）
│   └── favorites.js  # 收藏本地存储
├── components/
│   └── PlayerBar.vue # 全局底部播放条
├── pages/
│   ├── index/        # 首页：推荐歌曲 + 推荐 MV
│   ├── music-list/   # 歌曲列表 + 搜索过滤
│   ├── music-detail/ # 播放详情：进度、循环模式、播放列表
│   ├── mv-list/      # MV 列表 + 搜索过滤
│   ├── mv-detail/    # MV 播放
│   ├── search/       # 全局搜索（歌曲 + MV）+ 搜索历史
│   └── favorites/    # 我的收藏
└── static/           # 预留：自己的封面/音频/视频放这里
```

## 没有推到 GitHub

这一版只在本地 `~/workspace/music-app-v2/`，没有动原仓库。确认没问题后，由用户决定是否推到 `Justjy-byte/portfolio`（建议作为新文件夹或替换原 `projects/music-app/`，推之前先备份原项目）。
