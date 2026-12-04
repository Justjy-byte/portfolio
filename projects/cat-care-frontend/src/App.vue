<template>
  <header>
    <CatAvatar :size="96" />
    <h1>宠物猫养护记录</h1>
    <p>喂食 · 体重 · 疫苗 · 健康打卡，数据只存在你的浏览器里</p>
  </header>

  <nav>
    <button v-for="t in tabs" :key="t.key" :class="{ active: tab === t.key }" @click="tab = t.key">{{ t.label }}</button>
  </nav>

  <!-- 首页 -->
  <section v-if="tab === 'home'">
    <div class="card">
      <h2>猫咪档案 <span class="demo-badge">名字可改</span></h2>
      <div class="row">
        <div>
          <label>名字</label>
          <input v-model="catForm.name" placeholder="例如：小白" />
          <label>品种</label>
          <input v-model="catForm.breed" placeholder="例如：中华田园猫" />
        </div>
        <div>
          <label>年龄</label>
          <input v-model="catForm.age" placeholder="例如：1 岁" />
          <label>备注</label>
          <input v-model="catForm.note" placeholder="例如：白猫，金色眼睛" />
        </div>
      </div>
      <button class="primary" @click="saveCatProfile">保存档案</button>
      <p v-if="savedMsg" class="hint">{{ savedMsg }}</p>
    </div>

    <div class="card">
      <h2>今日总览（{{ today }})</h2>
      <div class="row">
        <div class="stat"><b>{{ todayTotal }}g</b><span>今日已喂食</span></div>
        <div class="stat"><b>{{ latest ? latest.kg + 'kg' : '—' }}</b><span>最新体重</span></div>
        <div class="stat"><b>{{ nextVax ? nextVax.name : '无待办' }}</b><span>{{ nextVax ? '下次：' + nextVax.date : '疫苗已全部完成' }}</span></div>
        <div class="stat"><b>{{ todayHealth ? todayHealth.appetite : '未打卡' }}</b><span>今日食欲</span></div>
      </div>
      <p class="hint">演示数据：首次打开会带几天示例记录，方便先看效果。请在各页面换成你家猫的真实记录。</p>
      <button class="ghost" @click="onClearAll">清空全部记录</button>
      <button class="ghost" @click="onResetDemo" style="margin-left: 8px">恢复演示数据</button>
    </div>
  </section>

  <!-- 喂食 -->
  <section v-if="tab === 'feed'">
    <div class="card">
      <h2>记一顿饭</h2>
      <div class="row">
        <div><label>日期</label><input type="date" v-model="feedForm.date" /></div>
        <div><label>时间</label><input type="time" v-model="feedForm.time" /></div>
      </div>
      <div class="row">
        <div>
          <label>食物</label>
          <select v-model="feedForm.food">
            <option>猫粮</option><option>猫罐头</option><option>冻干</option><option>猫条</option><option>水煮鸡胸肉</option><option>其他</option>
          </select>
        </div>
        <div><label>分量（克）</label><input type="number" min="1" v-model.number="feedForm.amount" /></div>
      </div>
      <button class="primary" @click="submitFeeding">添加喂食记录</button>
      <h3>今日已喂 {{ todayTotal }}g · 历史记录</h3>
      <RecordList :items="store.feedings" @remove="removeFeeding">
        <template #default="{ item }">{{ item.date }} {{ item.time }} · {{ item.food }} {{ item.amount }}g</template>
      </RecordList>
    </div>
  </section>

  <!-- 体重 -->
  <section v-if="tab === 'weight'">
    <div class="card">
      <h2>体重趋势</h2>
      <WeightChart :weights="store.weights" />
      <div class="row">
        <div><label>日期</label><input type="date" v-model="weightForm.date" /></div>
        <div><label>体重（kg）</label><input type="number" step="0.1" min="0.1" v-model.number="weightForm.kg" /></div>
      </div>
      <button class="primary" @click="submitWeight">添加体重记录</button>
      <h3>历史记录</h3>
      <ul class="list">
        <li v-for="w in [...store.weights].reverse()" :key="w.id">
          <span>{{ w.date }} · {{ w.kg }}kg</span>
          <button class="danger" @click="removeWeight(w.id)">删除</button>
        </li>
      </ul>
      <p v-if="!store.weights.length" class="hint">暂无记录。</p>
    </div>
  </section>

  <!-- 疫苗 -->
  <section v-if="tab === 'vaccine'">
    <div class="card">
      <h2>疫苗 / 驱虫计划</h2>
      <div class="row">
        <div><label>项目</label><input v-model="vaxForm.name" placeholder="例如：猫三联第三针" /></div>
        <div><label>日期</label><input type="date" v-model="vaxForm.date" /></div>
      </div>
      <label>备注</label>
      <input v-model="vaxForm.note" placeholder="例如：到期前一周提醒" />
      <button class="primary" @click="submitVaccine">添加计划</button>
      <h3>全部计划</h3>
      <ul class="list">
        <li v-for="v in store.vaccines" :key="v.id">
          <span>
            {{ v.date }} · {{ v.name }} <span v-if="v.note">（{{ v.note }}）</span>
            <span class="tag" :class="{ todo: v.status === 'todo', overdue: v.status === 'todo' && v.date < today }">{{ v.status === 'done' ? '已完成' : (v.date < today ? '已过期' : '待办') }}</span>
          </span>
          <span>
            <button class="ghost" @click="toggleVaccine(v.id)">{{ v.status === 'done' ? '改回待办' : '标记完成' }}</button>
            <button class="danger" @click="removeVaccine(v.id)">删除</button>
          </span>
        </li>
      </ul>
      <p v-if="!store.vaccines.length" class="hint">暂无记录。</p>
    </div>
  </section>

  <!-- 健康打卡 -->
  <section v-if="tab === 'health'">
    <div class="card">
      <h2>每日健康打卡</h2>
      <div class="row">
        <div><label>日期</label><input type="date" v-model="healthForm.date" /></div>
        <div>
          <label>食欲</label>
          <select v-model="healthForm.appetite"><option>好</option><option>一般</option><option>差</option></select>
        </div>
        <div>
          <label>精神</label>
          <select v-model="healthForm.energy"><option>好</option><option>一般</option><option>差</option></select>
        </div>
        <div>
          <label>排便</label>
          <select v-model="healthForm.litter"><option>正常</option><option>偏软</option><option>偏硬</option><option>异常</option></select>
        </div>
      </div>
      <label>备注</label>
      <input v-model="healthForm.note" placeholder="例如：今天玩得很开心" />
      <button class="primary" @click="submitHealth">添加打卡</button>
      <h3>打卡历史</h3>
      <RecordList :items="store.health" @remove="removeHealth">
        <template #default="{ item }">{{ item.date }} · 食欲{{ item.appetite }} / 精神{{ item.energy }} / 排便{{ item.litter }}<span v-if="item.note"> · {{ item.note }}</span></template>
      </RecordList>
    </div>
  </section>

  <footer>宠物猫养护记录 · Vue 3 + Vite · 数据仅保存在本地浏览器（localStorage），无后端、无账号</footer>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import CatAvatar from './components/CatAvatar.vue'
import WeightChart from './components/WeightChart.vue'
import RecordList from './components/RecordList.vue'
import {
  store, saveCat, addFeeding, removeFeeding, addWeight, removeWeight,
  addVaccine, toggleVaccine, removeVaccine, addHealth, removeHealth,
  todayStr, todayFeedingTotal, latestWeight, nextVaccine, resetDemo, clearAll
} from './store.js'

const tabs = [
  { key: 'home', label: '首页' },
  { key: 'feed', label: '喂食记录' },
  { key: 'weight', label: '体重记录' },
  { key: 'vaccine', label: '疫苗 / 驱虫' },
  { key: 'health', label: '健康打卡' }
]
const tab = ref('home')
const today = todayStr()
const savedMsg = ref('')

const todayTotal = computed(() => todayFeedingTotal())
const latest = computed(() => latestWeight())
const nextVax = computed(() => nextVaccine())
const todayHealth = computed(() => store.health.find(h => h.date === today))

const catForm = reactive({ ...store.cat })
function saveCatProfile() {
  saveCat({ ...catForm })
  savedMsg.value = '已保存。'
  setTimeout(() => (savedMsg.value = ''), 2000)
}

const feedForm = reactive({ date: today, time: '08:00', food: '猫粮', amount: 40 })
function submitFeeding() {
  if (!feedForm.date || !feedForm.amount || feedForm.amount <= 0) { alert('请填写日期和大于 0 的分量。'); return }
  addFeeding({ ...feedForm })
}

const weightForm = reactive({ date: today, kg: null })
function submitWeight() {
  if (!weightForm.date || !weightForm.kg || weightForm.kg <= 0) { alert('请填写日期和大于 0 的体重。'); return }
  addWeight({ ...weightForm })
}

const vaxForm = reactive({ name: '', date: today, note: '', status: 'todo' })
function submitVaccine() {
  if (!vaxForm.name || !vaxForm.date) { alert('请填写项目名称和日期。'); return }
  addVaccine({ ...vaxForm })
}

const healthForm = reactive({ date: today, appetite: '好', energy: '好', litter: '正常', note: '' })
function submitHealth() {
  if (!healthForm.date) { alert('请填写日期。'); return }
  addHealth({ ...healthForm })
}

function onClearAll() {
  if (confirm('确定清空全部记录吗？演示数据也会一起清掉。')) clearAll()
}
function onResetDemo() {
  if (confirm('恢复演示数据会覆盖当前全部记录，确定吗？')) resetDemo()
}
</script>
