# 宠物猫养护后端 API（学校项目，2026.12）

为自家猫养护前端（`projects/cat-care-frontend/`）写的配套后端。
它不是又一个机器学习模型，就是一个普通的 REST API：
前端原来只把记录存在浏览器 localStorage 里，这个后端把记录
存进 SQLite，提供增删改查、分页、校验和 API Key 鉴权。

> 定位：这才是后端版简历里和葡萄酒项目**不同领域**的第二个后端项目。
> 葡萄酒分类是离线模型、葡萄酒后端是把同一个模型包成服务，
> 这个项目和模型无关，证明的是写接口、管数据、写测试的后端基本功。

## 能证明什么

- REST 接口：喂食 / 体重 / 疫苗驱虫 / 健康打卡四类资源，都有增删改查
- 分页：列表支持 `?page=&page_size=`，返回 `total` / `total_pages`
- 校验：日期、时间、数字、必填字段不对都返回 400，带中文错误信息
- 鉴权：`X-API-Key` 请求头，缺 key 或 key 不对返回 401
- 测试：pytest 13 个测试，覆盖增删改查、分页、401 / 400 / 404（见下）

## 快速开始

```bash
pip install -r requirements.txt
cp .env.example .env        # 可选，默认就是演示 key
export CAT_CARE_API_KEY=demo-key-change-me   # 或写进 .env 后用你喜欢的方式加载
python app.py               # 默认跑在 http://127.0.0.1:5001
```

## 接口

除 `/` 和 `/health` 外，所有接口都要在请求头带 `X-API-Key`。

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/` | 服务信息和接口一览 |
| GET | `/health` | 探活，返回 `{"status": "ok"}` |
| GET | `/api/feedings` | 喂食记录列表，`?page=1&page_size=20` |
| POST | `/api/feedings` | 新增喂食记录 |
| GET | `/api/feedings/<id>` | 查一条记录 |
| PUT | `/api/feedings/<id>` | 改一条记录（只传要改的字段） |
| DELETE | `/api/feedings/<id>` | 删一条记录 |

把 `feedings` 换成 `weights` / `vaccines` / `health`，就是另外三类资源的同样接口。

分页返回示例：

```json
{"items": [...], "page": 1, "page_size": 20, "total": 5, "total_pages": 1}
```

错误返回示例：`{"error": "date 必须是 YYYY-MM-DD 格式"}`（400）。

## curl 例子

```bash
KEY=demo-key-change-me
curl http://127.0.0.1:5001/health

# 新增一条喂食记录
curl -X POST http://127.0.0.1:5001/api/feedings \
  -H "X-API-Key: $KEY" -H "Content-Type: application/json" \
  -d '{"date": "2026-12-07", "time": "08:00", "food": "猫粮", "amount": 40}'

# 分页查列表（第 1 页，每页 2 条）
curl "http://127.0.0.1:5001/api/feedings?page=1&page_size=2" -H "X-API-Key: $KEY"

# 不带 key 会返回 401
curl http://127.0.0.1:5001/api/feedings
```

## 各类记录的字段

- **feedings（喂食）**：`date`（YYYY-MM-DD）、`time`（HH:MM）、`food`（食物名）、`amount`（克数）
- **weights（体重）**：`date`、`kg`（公斤）
- **vaccines（疫苗/驱虫）**：`name`、`date`、`status`（`todo` / `done`，默认 `todo`）、`note`（可选）
- **health（健康打卡）**：`date`、`appetite`、`energy`、`litter`、`note`（可选）

字段和前端 `cat-care-frontend/src/store.js` 里用的演示数据一一对应，
前端以后可以把 localStorage 换成调这个接口。

## 测试

```bash
pytest -q
```

13 个测试，覆盖：探活、增删改查、四类资源创建、分页、
空列表、更新后未改字段保持原值、401（无 key / 错 key）、
400（缺字段、日期格式错、数量非数字、未知字段）、404（查不到的 id、
未知资源）、疫苗默认值。测试用临时 SQLite 文件，不碰开发用的数据库。

## 诚实说明（没做到的地方）

- 本地 SQLite 单文件数据库，没有公网部署；Flask 开发服务器只监听 127.0.0.1。
- 鉴权只有一个共享 API Key，不是真正的用户账号和登录；演示 key
  `demo-key-change-me` 只是占位，正式用必须换掉。
- 没有做压力测试、没有缓存、没有并发控制，不声称能上生产。
- 猫的名字、品种等信息仍在前端维护，本后端只管四类养护记录。
