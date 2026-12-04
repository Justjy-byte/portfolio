"""葡萄酒分类预测服务（Flask）。

把原课程项目 projects/wine-classification 的离线随机森林模型
变成一个能通过 HTTP 调用的预测服务，并把每次预测记到 SQLite。

模型说明（与原项目一致，不夸大）：
- 特征：wine_data.csv 里的 13 个化学特征
  alcohol, malic_acid, ash, alcalinity_of_ash, magnesium,
  total_phenols, flavanoids, nonflavanoid_phenols, proanthocyanins,
  color_intensity, hue, od280_od315, proline
- 模型：RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
- 重要：原项目里 StandardScaler 只用在 SVM 上，随机森林和决策树
  都是在原始特征上训练的。本服务沿用这一点：随机森林不做标准化，
  请求里的 13 个数直接送入模型，不要先缩放。
- 评估：原项目在 20% 测试集（random_state=42 划分）上随机森林
  准确率约为 96%。那是离线评估，不是线上接口的准确率。
  train_model.py 会先按同样的划分算一次测试集准确率再打印出来，
  然后用全部 178 行数据重新训练、保存为 model.pkl 供服务使用。

运行：
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
    pip install -r requirements.txt
    python train_model.py           # 生成 model.pkl（也可跳过，服务启动时自动训练）
    python app.py
    # 打开 http://127.0.0.1:5000
"""
import json
import os
import sqlite3
from datetime import datetime, timezone

from flask import Flask, jsonify, request, send_from_directory

try:
    import joblib
except ImportError:  # joblib 随 scikit-learn 一起安装，一般不会走到这里
    joblib = None

from train_model import FEATURES, MODEL_PATH, train_and_save

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "predictions.db")

app = Flask(__name__, static_folder="static")


def get_model():
    """启动时加载模型；model.pkl 不存在就现场训练一份。"""
    if not os.path.exists(MODEL_PATH):
        train_and_save()
    if joblib is None:
        raise RuntimeError("joblib 未安装，请先 pip install -r requirements.txt")
    return joblib.load(MODEL_PATH)


model = get_model()


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            features TEXT NOT NULL,
            predicted_class INTEGER NOT NULL,
            probabilities TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


init_db()


def parse_features(data):
    """接受两种 JSON 写法，返回按 FEATURES 顺序排好的 13 个数。

    写法 A：{"features": {"alcohol": 13.2, ...}} 或 {"alcohol": 13.2, ...}
    写法 B：{"features": [13.2, 2.5, ...]}（13 个数，按 FEATURES 顺序）
    缺失 / 非数字 / 非有限数都会返回错误信息。
    """
    if not isinstance(data, dict):
        return None, "请求体必须是 JSON 对象"
    payload = data.get("features", data)
    if isinstance(payload, dict):
        missing = [f for f in FEATURES if f not in payload]
        if missing:
            return None, f"缺少特征：{', '.join(missing)}"
        values = []
        for f in FEATURES:
            try:
                v = float(payload[f])
            except (TypeError, ValueError):
                return None, f"特征 {f} 不是数字：{payload[f]!r}"
            if v != v or v in (float("inf"), float("-inf")):
                return None, f"特征 {f} 不是有限数"
            values.append(v)
        return values, None
    if isinstance(payload, list):
        if len(payload) != len(FEATURES):
            return None, f"features 列表需要 {len(FEATURES)} 个数，收到 {len(payload)} 个"
        try:
            values = [float(v) for v in payload]
        except (TypeError, ValueError):
            return None, "features 列表里有非数字"
        return values, None
    return None, "features 必须是对象或 13 个数的列表"


def log_prediction(values, predicted_class, probabilities):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO predictions (created_at, features, predicted_class, probabilities)"
        " VALUES (?, ?, ?, ?)",
        (
            datetime.now(timezone.utc).isoformat(),
            json.dumps(dict(zip(FEATURES, values))),
            int(predicted_class),
            json.dumps(probabilities),
        ),
    )
    conn.commit()
    conn.close()


@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/health")
def health():
    return jsonify(
        {
            "status": "ok",
            "model": "RandomForestClassifier(n_estimators=100, random_state=42)",
            "n_features": len(FEATURES),
            "features": FEATURES,
            "classes": [0, 1, 2],
        }
    )


@app.route("/features")
def features():
    return jsonify({"features": FEATURES})


@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "请求体不是合法 JSON"}), 400
    values, err = parse_features(data)
    if err:
        return jsonify({"error": err}), 400
    proba = model.predict_proba([values])[0]
    predicted = int(model.predict([values])[0])
    probabilities = {f"class_{i}": round(float(p), 4) for i, p in enumerate(proba)}
    log_prediction(values, predicted, probabilities)
    return jsonify(
        {
            "predicted_class": predicted,
            "class_name": f"class_{predicted}",
            "probabilities": probabilities,
        }
    )


@app.route("/history")
def history():
    try:
        limit = int(request.args.get("limit", 20))
    except ValueError:
        limit = 20
    limit = max(1, min(limit, 100))
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT id, created_at, features, predicted_class, probabilities"
        " FROM predictions ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return jsonify(
        [
            {
                "id": r["id"],
                "created_at": r["created_at"],
                "features": json.loads(r["features"]),
                "predicted_class": r["predicted_class"],
                "probabilities": json.loads(r["probabilities"]),
            }
            for r in rows
        ]
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
