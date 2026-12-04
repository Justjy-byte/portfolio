// 收藏：本地存储，歌曲和 MV 用同一份逻辑，key 带类型前缀，避免串。
// 注意：原项目歌曲和 MV 各用一个 key、且没有任何页面能查看收藏，
// 这里统一成一个 key，并在“收藏” tab 里展示。

const KEY = 'music-fav-v2'

function read() {
  try {
    return uni.getStorageSync(KEY) || []
  } catch (e) {
    return []
  }
}

function write(list) {
  try {
    uni.setStorageSync(KEY, list)
  } catch (e) {}
}

export function favKey(type, id) {
  return type + ':' + id
}

export function isFav(type, id) {
  return read().indexOf(favKey(type, id)) !== -1
}

export function toggleFav(type, id) {
  const list = read()
  const k = favKey(type, id)
  const i = list.indexOf(k)
  if (i === -1) {
    list.push(k)
    write(list)
    return true
  }
  list.splice(i, 1)
  write(list)
  return false
}

export function getFavSongs(allTracks) {
  const list = read()
  return allTracks.filter(t => list.indexOf(favKey('song', t.id)) !== -1)
}

export function getFavMvs(allMvs) {
  const list = read()
  return allMvs.filter(m => list.indexOf(favKey('mv', m.id)) !== -1)
}
