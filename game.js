// 迷你做饭小游戏 · 欢乐小厨
// 原创单人网页游戏：接单 -> 选食材 -> 烹饪 -> 上菜 -> 结算
// 纯 HTML/CSS/JS，无构建步骤，无任何版权素材。

'use strict';

// ---------- 静态数据：食材 / 菜谱 / 关卡 ----------
var INGREDIENTS = [
  { id: 'tomato',  name: '番茄', color: '#e74c3c' },
  { id: 'egg',     name: '鸡蛋', color: '#f39c12' },
  { id: 'noodle',  name: '面条', color: '#d4a017' },
  { id: 'chicken', name: '鸡排', color: '#a0522d' },
  { id: 'rice',    name: '米饭', color: '#7f8c8d' },
  { id: 'apple',   name: '苹果', color: '#c0392b' },
  { id: 'banana',  name: '香蕉', color: '#d4a017' },
  { id: 'yogurt',  name: '酸奶', color: '#8e44ad' }
];

var DISHES = [
  { id: 'noodles', name: '番茄鸡蛋面', ingredients: ['tomato', 'egg', 'noodle'],
    cookTime: 5, price: 18, color: '#e67e22', short: '面' },
  { id: 'chicken-rice', name: '香煎鸡排饭', ingredients: ['chicken', 'rice'],
    cookTime: 7, price: 22, color: '#a0522d', short: '饭' },
  { id: 'salad', name: '水果沙拉', ingredients: ['apple', 'banana', 'yogurt'],
    cookTime: 4, price: 15, color: '#27ae60', short: '沙' }
];
var BAD_DISH = { id: 'bad', name: '黑暗料理', ingredients: [], cookTime: 3, price: 0, color: '#7f8c8d', short: '黑' };

// 每关 60 秒；订单间隔、订单存活时间、每关可选菜品逐关收紧。
var LEVELS = [
  { duration: 60, spawnInterval: 12, orderLife: 35, dishIds: ['noodles', 'salad'] },
  { duration: 60, spawnInterval: 9,  orderLife: 30, dishIds: ['noodles', 'chicken-rice', 'salad'] },
  { duration: 60, spawnInterval: 7,  orderLife: 25, dishIds: ['noodles', 'chicken-rice', 'salad'] }
];
var MAX_ORDERS = 3;

// ---------- 纯逻辑函数（不依赖 DOM，可单独测试） ----------
function findDishByIngredients(tray) {
  // tray 为食材 id 数组；只有与某菜谱食材集合完全一致才算对上。
  for (var i = 0; i < DISHES.length; i++) {
    var need = DISHES[i].ingredients;
    if (need.length !== tray.length) continue;
    var ok = need.every(function (id) { return tray.indexOf(id) !== -1; });
    if (ok) return DISHES[i];
  }
  return null;
}

function serveScore(dish, timeLeft, orderLife) {
  // 基础分 = 售价；剩余时间过半再 +5 奖励分。金币只给售价，不给奖励分。
  var bonus = timeLeft > orderLife / 2 ? 5 : 0;
  return { score: dish.price + bonus, coins: dish.price, bonus: bonus };
}

function calcAccuracy(served, missed, failedCooks) {
  var total = served + missed + failedCooks;
  if (total === 0) return 100;
  return Math.round(served / total * 100);
}

function pickDishForLevel(levelCfg, randomFn) {
  var ids = levelCfg.dishIds;
  var id = ids[Math.floor((randomFn || Math.random)() * ids.length)];
  for (var i = 0; i < DISHES.length; i++) if (DISHES[i].id === id) return DISHES[i];
  return DISHES[0];
}

function verdictFor(score, accuracy) {
  if (accuracy >= 90 && score >= 150) return '五星主厨！客人排着队等你的菜。';
  if (accuracy >= 75 && score >= 100) return '出色的一天！再练练速度就能冲五星。';
  if (accuracy >= 60) return '合格主厨，超时订单有点多，下一局先盯紧快到期的单。';
  return '今天有点手忙脚乱，先记住菜谱、一次只做一道菜，慢慢来。';
}

// 暴露给测试 / 预览页复用
if (typeof globalThis !== 'undefined') {
  globalThis.MiniCooking = {
    INGREDIENTS: INGREDIENTS, DISHES: DISHES, BAD_DISH: BAD_DISH, LEVELS: LEVELS,
    findDishByIngredients: findDishByIngredients, serveScore: serveScore,
    calcAccuracy: calcAccuracy, pickDishForLevel: pickDishForLevel, verdictFor: verdictFor
  };
}

// ---------- 游戏状态 ----------
var state = null;
var tickTimer = null;
var nextOrderId = 1;

function newState() {
  return {
    running: false, levelIndex: 0, levelTimeLeft: LEVELS[0].duration,
    spawnIn: 4, coins: 0, score: 0, served: 0, missed: 0, failedCooks: 0,
    wrongServes: 0, orders: [], tray: [], cooking: null, ready: [],
    selectedReadyId: null, over: false
  };
}

function $(id) { return document.getElementById(id); }

function showToast(msg) {
  var t = $('toast');
  t.textContent = msg;
  t.classList.remove('hidden');
  setTimeout(function () { t.classList.add('hidden'); }, 1800);
}

function ingredientById(id) {
  for (var i = 0; i < INGREDIENTS.length; i++) if (INGREDIENTS[i].id === id) return INGREDIENTS[i];
  return null;
}
function dishById(id) {
  if (id === 'bad') return BAD_DISH;
  for (var i = 0; i < DISHES.length; i++) if (DISHES[i].id === id) return DISHES[i];
  return null;
}

// ---------- 渲染 ----------
function renderAll() {
  renderHud(); renderOrders(); renderTray(); renderIngredients(); renderReady(); renderCook();
}
function renderHud() {
  $('hudLevel').textContent = '第 ' + (state.levelIndex + 1) + ' 关 / 共 3 关';
  $('hudTime').textContent = Math.ceil(state.levelTimeLeft) + ' 秒';
  $('hudCoins').textContent = state.coins;
  $('hudScore').textContent = state.score;
  $('hudServed').textContent = state.served + ' / ' + state.missed;
  $('hudAccuracy').textContent = calcAccuracy(state.served, state.missed, state.failedCooks) + '%';
}
function renderOrders() {
  var box = $('orders');
  box.innerHTML = '';
  $('ordersEmpty').style.display = state.orders.length ? 'none' : 'block';
  state.orders.forEach(function (o) {
    var dish = dishById(o.dishId);
    var card = document.createElement('div');
    card.className = 'order-card' + (o.timeLeft <= 8 ? ' urgent' : '');
    var pct = Math.max(0, o.timeLeft / o.life * 100);
    card.innerHTML =
      '<div class="order-dish"><span class="dish-tile" style="background:' + dish.color + '">' + dish.short + '</span>' + dish.name + '</div>' +
      '<div class="order-time">剩余 ' + Math.ceil(o.timeLeft) + ' 秒 · 售价 ' + dish.price + ' 金币</div>' +
      '<div class="order-bar"><div class="order-bar-fill' + (o.timeLeft <= 8 ? ' low' : '') + '" style="width:' + pct + '%"></div></div>';
    var btn = document.createElement('button');
    btn.className = 'btn primary order-serve';
    btn.textContent = '上菜';
    btn.onclick = function () { serveOrder(o.id); };
    card.appendChild(btn);
    box.appendChild(card);
  });
}
function renderTray() {
  var box = $('tray');
  box.innerHTML = '';
  if (!state.tray.length) {
    box.innerHTML = '<span class="tray-empty">备菜盘是空的，先选食材</span>';
  }
  state.tray.forEach(function (id) {
    var ing = ingredientById(id);
    var chip = document.createElement('button');
    chip.className = 'ing-btn in-tray';
    chip.innerHTML = '<span class="ing-tile" style="background:' + ing.color + '">' + ing.name.charAt(0) + '</span>' + ing.name;
    chip.title = '点一下拿下来';
    chip.onclick = function () { removeFromTray(id); };
    box.appendChild(chip);
  });
  var dish = findDishByIngredients(state.tray);
  var btn = $('cookBtn');
  btn.disabled = state.tray.length < 2 || !!state.cooking;
  if (state.cooking) $('cookHint').textContent = '正在烹饪，请稍等……';
  else if (dish) $('cookHint').textContent = '食材齐了，可以做「' + dish.name + '」（' + dish.cookTime + ' 秒）';
  else if (state.tray.length >= 2) $('cookHint').textContent = '食材对不上菜谱，做了会变成黑暗料理';
  else $('cookHint').textContent = '先选食材';
}
function renderIngredients() {
  var box = $('ingredients');
  box.innerHTML = '';
  INGREDIENTS.forEach(function (ing) {
    var b = document.createElement('button');
    b.className = 'ing-btn' + (state.tray.indexOf(ing.id) !== -1 ? ' in-tray' : '');
    b.innerHTML = '<span class="ing-tile" style="background:' + ing.color + '">' + ing.name.charAt(0) + '</span>' + ing.name;
    b.onclick = function () { toggleIngredient(ing.id); };
    box.appendChild(b);
  });
}
function renderReady() {
  var box = $('readyArea');
  box.innerHTML = '';
  if (!state.ready.length) {
    box.innerHTML = '<span class="tray-empty">出餐区是空的</span>';
    return;
  }
  state.ready.forEach(function (r) {
    var dish = dishById(r.dishId);
    var d = document.createElement('button');
    d.className = 'ready-dish' + (state.selectedReadyId === r.id ? ' selected' : '') + (r.dishId === 'bad' ? ' bad' : '');
    d.innerHTML = '<span class="dish-tile" style="background:' + dish.color + '">' + dish.short + '</span>' + dish.name;
    d.title = r.dishId === 'bad' ? '黑暗料理：上给谁都会被退回来' : '点一下选中，再点订单上菜';
    d.onclick = function () {
      state.selectedReadyId = (state.selectedReadyId === r.id) ? null : r.id;
      renderReady();
    };
    box.appendChild(d);
  });
}
function renderCook() {
  var stove = $('stove');
  if (!state.cooking) { stove.classList.add('hidden'); return; }
  stove.classList.remove('hidden');
  var dish = dishById(state.cooking.dishId);
  $('stoveDish').textContent = '正在烹饪：' + dish.name;
  $('stoveTime').textContent = '剩余 ' + state.cooking.timeLeft.toFixed(1) + ' 秒';
  $('stoveBar').style.width = ((1 - state.cooking.timeLeft / dish.cookTime) * 100) + '%';
}
function renderRecipes() {
  var box = $('recipes');
  box.innerHTML = '';
  DISHES.forEach(function (d) {
    var need = d.ingredients.map(function (id) { return ingredientById(id).name; }).join(' + ');
    var card = document.createElement('div');
    card.className = 'recipe-card';
    card.innerHTML = '<h3><span class="dish-tile" style="background:' + d.color + '">' + d.short + '</span> ' + d.name + '</h3>' +
      '<p>食材：' + need + '</p><p>烹饪 ' + d.cookTime + ' 秒 · <span class="recipe-price">' + d.price + ' 金币</span></p>';
    box.appendChild(card);
  });
  var start = $('startRecipes');
  if (start) {
    start.innerHTML = '<h3>今日菜单</h3>' + DISHES.map(function (d) {
      return '<p>' + d.name + '：' + d.ingredients.map(function (id) { return ingredientById(id).name; }).join(' + ') +
        ' · ' + d.cookTime + ' 秒 · ' + d.price + ' 金币</p>';
    }).join('');
  }
}

// ---------- 操作 ----------
function toggleIngredient(id) {
  if (!state.running) return;
  var i = state.tray.indexOf(id);
  if (i !== -1) state.tray.splice(i, 1);
  else state.tray.push(id);
  renderTray(); renderIngredients();
}
function removeFromTray(id) {
  var i = state.tray.indexOf(id);
  if (i !== -1) state.tray.splice(i, 1);
  renderTray(); renderIngredients();
}
function startCooking() {
  if (!state.running || state.cooking || state.tray.length < 2) return;
  var dish = findDishByIngredients(state.tray) || BAD_DISH;
  state.cooking = { dishId: dish.id, timeLeft: dish.cookTime };
  state.tray = [];
  renderAll();
}
function finishCooking() {
  var dish = dishById(state.cooking.dishId);
  state.cooking = null;
  if (dish.id === 'bad') {
    state.failedCooks++;
    showToast('做出了黑暗料理……食材白白浪费了');
  } else {
    showToast('「' + dish.name + '」做好了，快上菜！');
  }
  state.ready.push({ id: 'r' + Date.now() + Math.floor(Math.random() * 1000), dishId: dish.id });
  if (state.ready.length > 3) state.ready.shift();
  renderAll();
}
function serveOrder(orderId) {
  if (!state.running) return;
  var oi = -1;
  for (var i = 0; i < state.orders.length; i++) if (state.orders[i].id === orderId) oi = i;
  if (oi === -1) return;
  var order = state.orders[oi];
  // 优先用选中的菜；没选中就找第一道对得上的菜。
  var ri = -1;
  if (state.selectedReadyId) {
    for (var j = 0; j < state.ready.length; j++) {
      if (state.ready[j].id === state.selectedReadyId) { ri = j; break; }
    }
    if (ri !== -1 && state.ready[ri].dishId !== order.dishId) {
      showToast('这道菜不是客人点的，别上错了');
      state.wrongServes++;
      return;
    }
  }
  if (ri === -1) {
    for (var k = 0; k < state.ready.length; k++) {
      if (state.ready[k].dishId === order.dishId) { ri = k; break; }
    }
  }
  if (ri === -1) { showToast('出餐区没有客人点的这道菜，先做出来'); return; }
  var dish = dishById(order.dishId);
  var result = serveScore(dish, order.timeLeft, order.life);
  state.score += result.score;
  state.coins += result.coins;
  state.served++;
  state.ready.splice(ri, 1);
  state.selectedReadyId = null;
  state.orders.splice(oi, 1);
  showToast('上菜成功！+' + result.coins + ' 金币' + (result.bonus ? '（快速上菜 +5 分）' : ''));
  renderAll();
}

// ---------- 关卡与主循环 ----------
function spawnOrder() {
  if (state.orders.length >= MAX_ORDERS) return;
  var cfg = LEVELS[state.levelIndex];
  var dish = pickDishForLevel(cfg);
  state.orders.push({ id: nextOrderId++, dishId: dish.id, timeLeft: cfg.orderLife, life: cfg.orderLife });
}
function nextLevel() {
  state.levelIndex++;
  if (state.levelIndex >= LEVELS.length) { endGame(); return; }
  state.levelTimeLeft = LEVELS[state.levelIndex].duration;
  state.spawnIn = 4;
  state.orders = [];
  var banner = $('levelBanner');
  banner.textContent = '第 ' + (state.levelIndex + 1) + ' 关开始！订单更快、时间更紧';
  banner.classList.remove('hidden');
  setTimeout(function () { banner.classList.add('hidden'); }, 2500);
  renderAll();
}
function endGame() {
  state.running = false; state.over = true;
  clearInterval(tickTimer);
  $('gameScreen').classList.add('hidden');
  $('endScreen').classList.remove('hidden');
  var acc = calcAccuracy(state.served, state.missed, state.failedCooks);
  $('summary').innerHTML =
    '<div>总分<b>' + state.score + '</b></div>' +
    '<div>金币<b>' + state.coins + '</b></div>' +
    '<div>成功上菜<b>' + state.served + '</b></div>' +
    '<div>超时订单<b>' + state.missed + '</b></div>' +
    '<div>准确率<b>' + acc + '%</b></div>' +
    '<div>黑暗料理 / 上错菜<b>' + state.failedCooks + ' / ' + state.wrongServes + '</b></div>';
  $('verdict').textContent = verdictFor(state.score, acc);
}
function tick() {
  if (!state.running) return;
  var dt = 0.1;
  state.levelTimeLeft -= dt;
  state.spawnIn -= dt;
  if (state.spawnIn <= 0) {
    spawnOrder();
    state.spawnIn = LEVELS[state.levelIndex].spawnInterval;
  }
  if (state.cooking) {
    state.cooking.timeLeft -= dt;
    if (state.cooking.timeLeft <= 0) finishCooking();
  }
  for (var i = state.orders.length - 1; i >= 0; i--) {
    state.orders[i].timeLeft -= dt;
    if (state.orders[i].timeLeft <= 0) {
      state.orders.splice(i, 1);
      state.missed++;
      showToast('一份订单超时了……');
    }
  }
  if (state.levelTimeLeft <= 0) { nextLevel(); return; }
  renderAll();
}
function startGame() {
  state = newState();
  state.running = true;
  nextOrderId = 1;
  $('startScreen').classList.add('hidden');
  $('endScreen').classList.add('hidden');
  $('gameScreen').classList.remove('hidden');
  clearInterval(tickTimer);
  tickTimer = setInterval(tick, 100);
  renderRecipes(); renderAll();
}

// ---------- 入口（只在浏览器里绑定） ----------
if (typeof document !== 'undefined') {
  document.addEventListener('DOMContentLoaded', function () {
    renderRecipes();
    $('startBtn').addEventListener('click', startGame);
    $('playAgainBtn').addEventListener('click', startGame);
    $('restartBtn').addEventListener('click', startGame);
    $('cookBtn').addEventListener('click', startCooking);
    $('clearTrayBtn').addEventListener('click', function () {
      if (!state || !state.running) return;
      state.tray = [];
      renderTray(); renderIngredients();
    });
  });
}
