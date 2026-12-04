# 葡萄酒分类预测服务（wine-backend）

学校项目：把课程项目 `projects/wine-classification` 里的离线葡萄酒分类
实验，做成了一个能通过 HTTP 调用的后端预测服务。

## 它是什么

- 模型：随机森林 `RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)`，
  与原课程项目完全相同的配置。
- 数据：`wine_data.csv`，178 行样本，13 个化学特征，目标是 3 类葡萄酒（0 / 1 / 2）。
  特征名：alcohol、malic_acid、ash、alcalinity_of_ash、magnesium、total_phenols、
  flavanoids、nonflavanoid_phenols、proanthocyanins、color_intensity、hue、
  od280_od315、proline。
- 服务：Flask（选它是因为轻、单文件、容易讲清楚；不需要 FastAPI 的
  异步能力，这个服务是同步预测，Flask 足够）。
- 每次预测都会记到本地 SQLite（`predictions.db`，不提交到仓库）。

## 关于准确率——如实说明

- 原课程项目报告的测试集准确率是 **96%**。
- 本服务在 2026-12-04 用 scikit-learn 1.9.1、按原项目同样的划分
  （`test_size=0.2, random_state=42`）复跑：36 个测试样本全部预测正确，
  即 **100%**。两个数字不一样，可能来自 scikit-learn 版本或数据版本
  的差异；测试集只有 36 个样本，这个数字本身波动就很大。
- 无论写哪一个，都只是**离线评估**，不是线上接口的准确率。
  服务启动后用的模型是拿全部 178 行重新训练的，没有再留测试集。
- 实测三类样本各取一行调用接口，预测结果与真实类别一致：
  class_0 概率 0.89、class_1 概率 0.99、class_2 概率 0.92。

## 关于标准化——容易讲错的点，写清楚

原项目里 `StandardScaler` **只用在 SVM 上**，随机森林和决策树都是在
原始特征上训练的。本服务沿用这一点：随机森林**不做标准化**，
请求里的 13 个数直接送入模型。如果面试被问“为什么不用 scaler”，
答案就是：树模型对特征量纲不敏感，原项目也是这么做的。

## 接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/` | 网页表单：填 13 个特征，点预测看结果（带示例数据） |
| GET | `/health` | 服务状态、模型名、13 个特征名 |
| GET | `/features` | 13 个特征名列表 |
| POST | `/predict` | 预测。请求体两种写法都可以（见下） |
| GET | `/history?limit=20` | 最近预测记录，默认 20 条，最多 100 条 |

`POST /predict` 请求体写法 A（对象，推荐）：

```json
{
  "features": {
    "alcohol": 13.2484, "malic_acid": 2.5927, "ash": 2.7571,
    "alcalinity_of_ash": 23.3606, "magnesium": 69.6229,
    "total_phenols": 1.7921, "flavanoids": 1.9943,
    "nonflavanoid_phenols": 0.3639, "proanthocyanins": 1.1970,
    "color_intensity": 4.6692, "hue": 1.0143,
    "od280_od315": 3.3481, "proline": 541.8071
  }
}
```

写法 B（13 个数的列表，按上面特征名顺序）：

```json
{"features": [13.2484, 2.5927, 2.7571, 23.3606, 69.6229, 1.7921, 1.9943, 0.3639, 1.1970, 4.6692, 1.0143, 3.3481, 541.8071]}
```

返回（上面例子是数据集中第一行，真实类别 class_0）：

```json
{
  "predicted_class": 0,
  "class_name": "class_0",
  "probabilities": {"class_0": 0.89, "class_1": 0.07, "class_2": 0.04}
}
```

特征缺失、非数字、请求体不是 JSON 时返回 400 和错误说明，且**不会**记入历史。

## 本地运行

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python train_model.py            # 训练并保存 model.pkl（也可跳过，服务启动时自动训练）
python app.py
# 打开 http://127.0.0.1:5000
```

实测环境：Python 3.12.3，Flask 3.1.3，scikit-learn 1.9.1，pandas 3.1.2。

示例 curl（数据集第一行，真实类别 class_0）：

```bash
curl -X POST http://127.0.0.1:5000/predict \
  -H 'Content-Type: application/json' \
  -d '{"features": {"alcohol": 13.2484, "malic_acid": 2.5927, "ash": 2.7571, "alcalinity_of_ash": 23.3606, "magnesium": 69.6229, "total_phenols": 1.7921, "flavanoids": 1.9943, "nonflavanoid_phenols": 0.3639, "proanthocyanins": 1.1970, "color_intensity": 4.6692, "hue": 1.0143, "od280_od315": 3.3481, "proline": 541.8071}}'
```

## 文件说明

| 文件 | 说明 |
| --- | --- |
| `app.py` | Flask 服务：路由、参数校验、SQLite 记录 |
| `train_model.py` | 训练脚本：先按原划分评估，再用全部数据训练并保存 `model.pkl` |
| `wine_data.csv` | 训练数据（与 `projects/wine-classification` 里的同一份） |
| `requirements.txt` | 依赖：Flask、scikit-learn、pandas、numpy、joblib |
| `static/index.html` | 网页表单 + 历史记录页面 |
| `model.pkl` / `predictions.db` | 启动时自动生成，**不提交**（见 `.gitignore`） |

## 现状与边界

- 学校项目，未上线、未部署。`app.py` 用的是 Flask 自带开发服务器，
  只监听 `127.0.0.1`，不要直接拿它当生产服务；生产部署需要
  Gunicorn / uWSGI 这类 WSGI 服务器 + 反向代理。
- 没有登录、鉴权和限流；`predictions.db` 是本地 SQLite 单文件，
  不适合多人并发写入。
- 类别名只有 `class_0 / class_1 / class_2`，原始数据里没有给这三类
  起中文名，这里不编造。
