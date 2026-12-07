# 葡萄酒分类预测 · 前端

Vue 3 + TypeScript + Pinia 的前端层，接我自己的 Flask 预测服务
[`wine-backend`](../wine-backend/)。**这个项目的重点不是又做一个
葡萄酒模型，而是前后端联调**：类型化 API 客户端、Pinia 集中管理状态、
加载 / 空 / 错误三种界面状态都真实存在、可以演示。

> 学校项目 · 未公网部署。后端只监听本地（127.0.0.1:5000），本前端
> 无账号、无鉴权、无分页（历史接口最多取 20 条）。

## 功能

- **预测表单**：13 个化学特征，默认值取自 `wine_data.csv` 第 1 行
  真实样本（类别 class_0），可直接提交试一次，也可逐项修改。
- **预测结果**：调后端 `POST /predict`，显示预测类别和三类概率，
  概率用手写 SVG 条形图展示（没引图表库）。
- **预测历史**：调后端 `GET /history`，列出最近 20 条记录。
- **三种界面状态都做出来了**：
  - 加载态：提交时按钮禁用并显示“预测中……”，历史加载时显示转圈；
  - 空态：后端正常、但一条历史记录都没有时，明确显示“还没有预测记录”，
    而不是把空白当成出错；
  - 错误态：连不上后端时，页面顶部和表单都给出明确原因和解决办法，
    并提供“进入演示模式”——演示模式用标注过的示例数据走同一套界面，
    始终标明“演示数据，非真实预测”，绝不冒充真实结果。

## 技术栈

Vue 3 + TypeScript + Vite + Pinia。状态全部集中在
`src/stores/prediction.ts`（mode / status / result / history 三态），
API 调用全部经过类型化的 `src/api/client.ts`（`fetch` + 15 秒超时，
网络不通、HTTP 错误、超时都抛 `ApiError` 并在界面上显示）。

## 怎么运行

先启动后端（另一个项目，同一仓库 `projects/wine-backend/`）：

```bash
cd ../wine-backend-service   # 或仓库里的 projects/wine-backend
pip install -r requirements.txt
python app.py                # 监听 http://127.0.0.1:5000
```

再启动本前端：

```bash
npm install
npm run dev                  # 打开 http://127.0.0.1:5173
# 或 npm run build && npm run preview
```

后端地址从环境变量读，默认 `http://127.0.0.1:5000`：

```bash
cp .env.example .env   # 改里面的 VITE_API_BASE_URL
```

## 实测情况（2026-12-07，本地）

- `npm install` + `npm run build`（含 `vue-tsc` 类型检查）通过；
  `vite preview` 页面返回 HTTP 200。
- 后端真实联调跑通过：启动本地 Flask 后端（`python app.py`），
  `GET /health` 返回 ok；用表单默认值（wine_data.csv 第 1 行）
  调 `POST /predict`，返回 `predicted_class: 0`，概率
  class_0 0.89 / class_1 0.07 / class_2 0.04；随后 `GET /history`
  返回了这条刚记入 SQLite 的记录。浏览器端的前端代码（fetch 调用）
  与 curl 实测用的是同一套接口和同一份默认样本。
- 后端没启动时，界面进入错误态并可切演示模式（演示数据已在
  `src/data/mock.ts` 中标注来源）。
- 未验证：没有在真机 / 微信里测试；没有公网部署，前后端都在本地跑；
  没有用无头浏览器对 Vue 页面做点击交互测试（只做了构建、HTTP 200
  和后端 curl 联调）。

## 局限（面试时照实说）

- 96% 是原葡萄酒分类项目的离线测试集准确率，不是本次接口预测的准确率。
- 没有登录、权限、分页；历史只取最近 20 条。
- 演示模式的结果是写死的示例，不是模型算出来的，界面上有明确标注。
