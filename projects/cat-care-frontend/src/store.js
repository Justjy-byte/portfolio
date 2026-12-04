// 单一数据层：所有记录都存在这里，统一读写 localStorage。
// key: 'cat-care-v1'。首次打开没有数据时写入演示数据（明确标注为演示）。
import { reactive } from 'vue'

const KEY = 'cat-care-v1'

function daysAgo(n) {
  const d = new Date()
  d.setDate(d.getDate() - n)
  return d.toISOString().slice(0, 10)
}

function uid() {
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 7)
}

export function seedData() {
  return {
    // 猫咪名字默认是占位文案，用户在首页可改；不要把它当成真实名字。
    cat: { name: '我的猫', breed: '中华田园猫', age: '1 岁', note: '白猫，金色眼睛，粉色耳朵和鼻子' },
    feedings: [
      { id: uid() + '1', date: daysAgo(0), time: '08:00', food: '猫粮', amount: 40 },
      { id: uid() + '2', date: daysAgo(0), time: '12:30', food: '猫罐头', amount: 80 },
      { id: uid() + '3', date: daysAgo(0), time: '18:00', food: '猫粮', amount: 40 },
      { id: uid() + '4', date: daysAgo(1), time: '08:10', food: '猫粮', amount: 40 },
      { id: uid() + '5', date: daysAgo(1), time: '18:20', food: '猫罐头', amount: 80 },
      { id: uid() + '6', date: daysAgo(2), time: '08:05', food: '猫粮', amount: 40 }
    ],
    weights: [
      { id: uid() + 'w1', date: daysAgo(14), kg: 3.6 },
      { id: uid() + 'w2', date: daysAgo(10), kg: 3.7 },
      { id: uid() + 'w3', date: daysAgo(7), kg: 3.7 },
      { id: uid() + 'w4', date: daysAgo(3), kg: 3.8 },
      { id: uid() + 'w5', date: daysAgo(0), kg: 3.8 }
    ],
    vaccines: [
      { id: uid() + 'v1', name: '猫三联第一针', date: daysAgo(30), status: 'done', note: '已接种' },
      { id: uid() + 'v2', name: '猫三联第二针', date: daysAgo(9), status: 'done', note: '已接种' },
      { id: uid() + 'v3', name: '狂犬疫苗', date: daysAgo(-20), status: 'todo', note: '到期前一周提醒' },
      { id: uid() + 'v4', name: '体内驱虫', date: daysAgo(-5), status: 'todo', note: '每月一次' },
      { id: uid() + 'v5', name: '体外驱虫', date: daysAgo(2), status: 'done', note: '已完成' }
    ],
    health: [
      { id: uid() + 'h1', date: daysAgo(1), appetite: '好', energy: '好', litter: '正常', note: '玩得很开心' },
      { id: uid() + 'h2', date: daysAgo(0), appetite: '好', energy: '一般', litter: '正常', note: '' }
    ]
  }
}

function load() {
  try {
    const raw = localStorage.getItem(KEY)
    if (raw) return JSON.parse(raw)
  } catch (e) { /* 损坏的数据直接丢弃，用演示数据重建 */ }
  const data = seedData()
  localStorage.setItem(KEY, JSON.stringify(data))
  return data
}

export const store = reactive(load())

export function save() {
  localStorage.setItem(KEY, JSON.stringify(store))
}

export function addFeeding(entry) {
  store.feedings.unshift({ id: uid(), ...entry })
  save()
}

export function removeFeeding(id) {
  store.feedings = store.feedings.filter(f => f.id !== id)
  save()
}

export function addWeight(entry) {
  store.weights.push({ id: uid(), ...entry })
  store.weights.sort((a, b) => a.date.localeCompare(b.date))
  save()
}

export function removeWeight(id) {
  store.weights = store.weights.filter(w => w.id !== id)
  save()
}

export function addVaccine(entry) {
  store.vaccines.push({ id: uid(), ...entry })
  store.vaccines.sort((a, b) => a.date.localeCompare(b.date))
  save()
}

export function toggleVaccine(id) {
  const v = store.vaccines.find(v => v.id === id)
  if (v) {
    v.status = v.status === 'done' ? 'todo' : 'done'
    save()
  }
}

export function removeVaccine(id) {
  store.vaccines = store.vaccines.filter(v => v.id !== id)
  save()
}

export function addHealth(entry) {
  store.health.unshift({ id: uid(), ...entry })
  save()
}

export function removeHealth(id) {
  store.health = store.health.filter(h => h.id !== id)
  save()
}

export function saveCat(cat) {
  Object.assign(store.cat, cat)
  save()
}

/** 清空全部记录（演示数据一起清掉），之后重新写入一份演示数据。 */
export function resetDemo() {
  const data = seedData()
  store.cat = data.cat
  store.feedings = data.feedings
  store.weights = data.weights
  store.vaccines = data.vaccines
  store.health = data.health
  save()
}

export function clearAll() {
  store.feedings = []
  store.weights = []
  store.vaccines = []
  store.health = []
  save()
}

export function todayStr() {
  return new Date().toISOString().slice(0, 10)
}

export function todayFeedingTotal() {
  const t = todayStr()
  return store.feedings.filter(f => f.date === t).reduce((s, f) => s + Number(f.amount || 0), 0)
}

export function latestWeight() {
  return store.weights.length ? store.weights[store.weights.length - 1] : null
}

/** 最近的一条待办疫苗（按日期最近的未完成项）。 */
export function nextVaccine() {
  const todo = store.vaccines.filter(v => v.status === 'todo').sort((a, b) => a.date.localeCompare(b.date))
  return todo.length ? todo[0] : null
}
