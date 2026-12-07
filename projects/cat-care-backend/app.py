"""宠物猫养护后端 API（学校项目）。

为自家猫养护前端（projects/cat-care-frontend/）写的配套后端，
不是又一个机器学习模型：它就是一个普通的 REST API，
证明后端的基本功——持久化、分页、校验、鉴权和测试。

技术：Flask + 标准库 sqlite3，不用 ORM，单文件 app.py。
运行：先装依赖，再设 API Key，见 README.md。
"""
import os
import re
import sqlite3
from datetime import datetime

from flask import Flask, g, jsonify, request

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")

# 每个资源的字段定义：字段名 -> (是否必填, 校验函数)
# 校验函数返回清洗后的值，失败时抛 ValueError(错误信息)。
RESOURCES = {
    "feedings": {
        "table": "feedings",
        "fields": {
            "date": (True, lambda v: _date(v)),
            "time": (True, lambda v: _time(v)),
            "food": (True, lambda v: _str(v, "food", 100)),
            "amount": (True, lambda v: _number(v, "amount", 0, 10000)),
        },
    },
    "weights": {
        "table": "weights",
        "fields": {
            "date": (True, lambda v: _date(v)),
            "kg": (True, lambda v: _number(v, "kg", 0, 50)),
        },
    },
    "vaccines": {
        "table": "vaccines",
        "fields": {
            "name": (True, lambda v: _str(v, "name", 100)),
            "date": (True, lambda v: _date(v)),
            "status": (False, lambda v: _enum(v, "status", ("todo", "done"))),
            "note": (False, lambda v: _str(v, "note", 500, allow_empty=True)),
        },
    },
    "health": {
        "table": "health",
        "fields": {
            "date": (True, lambda v: _date(v)),
            "appetite": (True, lambda v: _str(v, "appetite", 20)),
            "energy": (True, lambda v: _str(v, "energy", 20)),
            "litter": (True, lambda v: _str(v, "litter", 20)),
            "note": (False, lambda v: _str(v, "note", 500, allow_empty=True)),
        },
    },
}


def _date(v):
    if not isinstance(v, str) or not DATE_RE.match(v):
        raise ValueError("date 必须是 YYYY-MM-DD 格式")
    try:
        datetime.strptime(v, "%Y-%m-%d")
    except ValueError:
        raise ValueError("date 不是一个真实日期")
    return v


def _time(v):
    if not isinstance(v, str) or not TIME_RE.match(v):
        raise ValueError("time 必须是 HH:MM 格式（24 小时制）")
    return v


def _str(v, name, max_len, allow_empty=False):
    if not isinstance(v, str) or (not v.strip() and not allow_empty):
        raise ValueError(f"{name} 必须是非空字符串")
    if len(v) > max_len:
        raise ValueError(f"{name} 最长 {max_len} 个字符")
    return v.strip()


def _number(v, name, low, high):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ValueError(f"{name} 必须是数字")
    if not low < float(v) < high:
        raise ValueError(f"{name} 必须在 {low} 和 {high} 之间")
    return float(v)


def _enum(v, name, allowed):
    if v not in allowed:
        raise ValueError(f"{name} 只能是 {', '.join(allowed)} 之一")
    return v


def _validate(resource, payload, partial=False):
    """校验请求体，返回清洗后的字段字典；失败抛 ValueError。"""
    if not isinstance(payload, dict):
        raise ValueError("请求体必须是 JSON 对象")
    cleaned = {}
    for field, (required, check) in RESOURCES[resource]["fields"].items():
        if field not in payload or payload[field] is None:
            if required and not partial:
                raise ValueError(f"缺少必填字段：{field}")
            continue
        cleaned[field] = check(payload[field])
    unknown = set(payload) - set(RESOURCES[resource]["fields"])
    if unknown:
        raise ValueError(f"未知字段：{', '.join(sorted(unknown))}")
    return cleaned


SCHEMA = """
CREATE TABLE IF NOT EXISTS feedings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL, time TEXT NOT NULL,
    food TEXT NOT NULL, amount REAL NOT NULL,
    created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS weights (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL, kg REAL NOT NULL,
    created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS vaccines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL, date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'todo', note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS health (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL, appetite TEXT NOT NULL,
    energy TEXT NOT NULL, litter TEXT NOT NULL, note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
"""


def create_app(db_path=None, api_key=None):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path or os.environ.get(
        "CAT_CARE_DB", os.path.join(os.path.dirname(__file__), "cat_care.db")
    )
    app.config["API_KEY"] = api_key or os.environ.get(
        "CAT_CARE_API_KEY", "demo-key-change-me"
    )

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB_PATH"])
            g.db.row_factory = sqlite3.Row
            g.db.executescript(SCHEMA)
            g.db.commit()
        return g.db

    @app.teardown_appcontext
    def close_db(_exc):
        conn = g.pop("db", None)
        if conn is not None:
            conn.close()

    def _require_key():
        # / 和 /health 不鉴权，方便探活；其余接口都要带 X-API-Key。
        if request.path in ("/", "/health"):
            return None
        key = request.headers.get("X-API-Key")
        if not key or key != app.config["API_KEY"]:
            return jsonify({"error": "未授权：请在 X-API-Key 请求头中提供有效的 API Key"}), 401
        return None

    @app.before_request
    def _auth():
        return _require_key()

    @app.errorhandler(400)
    def _bad_request(_e):
        return jsonify({"error": "请求格式错误"}), 400

    @app.errorhandler(404)
    def _not_found(_e):
        return jsonify({"error": "资源不存在"}), 404

    @app.errorhandler(405)
    def _not_allowed(_e):
        return jsonify({"error": "不支持的请求方法"}), 405

    @app.get("/")
    def index():
        return jsonify({
            "service": "cat-care-backend",
            "description": "宠物猫养护后端 API（学校项目）：喂食 / 体重 / 疫苗驱虫 / 健康打卡",
            "resources": list(RESOURCES),
            "endpoints": {
                "health": "GET /health",
                "list": "GET /api/<资源>?page=1&page_size=20",
                "create": "POST /api/<资源>",
                "get": "GET /api/<资源>/<id>",
                "update": "PUT /api/<资源>/<id>",
                "delete": "DELETE /api/<资源>/<id>",
            },
            "auth": "除 / 和 /health 外，请求头需带 X-API-Key",
        })

    @app.get("/health")
    def health():
        try:
            db().execute("SELECT 1").fetchone()
            return jsonify({"status": "ok"})
        except sqlite3.Error:
            return jsonify({"status": "error", "error": "数据库不可用"}), 500

    def _row(resource, row_id):
        row = db().execute(
            f"SELECT * FROM {RESOURCES[resource]['table']} WHERE id = ?", (row_id,)
        ).fetchone()
        return dict(row) if row else None

    @app.get("/api/<resource>")
    def list_items(resource):
        if resource not in RESOURCES:
            return jsonify({"error": f"未知资源：{resource}"}), 404
        try:
            page = int(request.args.get("page", 1))
            page_size = int(request.args.get("page_size", 20))
        except ValueError:
            return jsonify({"error": "page 和 page_size 必须是整数"}), 400
        if page < 1:
            return jsonify({"error": "page 必须从 1 开始"}), 400
        page_size = min(max(page_size, 1), 100)
        conn = db()
        total = conn.execute(
            f"SELECT COUNT(*) FROM {RESOURCES[resource]['table']}"
        ).fetchone()[0]
        rows = conn.execute(
            f"SELECT * FROM {RESOURCES[resource]['table']} "
            "ORDER BY date DESC, id DESC LIMIT ? OFFSET ?",
            (page_size, (page - 1) * page_size),
        ).fetchall()
        total_pages = (total + page_size - 1) // page_size
        return jsonify({
            "items": [dict(r) for r in rows],
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": total_pages,
        })

    @app.post("/api/<resource>")
    def create_item(resource):
        if resource not in RESOURCES:
            return jsonify({"error": f"未知资源：{resource}"}), 404
        try:
            cleaned = _validate(resource, request.get_json(silent=True))
        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        now = datetime.now().isoformat(timespec="seconds")
        fields = list(cleaned)
        # vaccines / health 的可选字段没填时用默认值。
        defaults = {"status": "todo", "note": ""}
        for f, d in defaults.items():
            if f in RESOURCES[resource]["fields"] and f not in cleaned:
                cleaned[f] = d
                fields.append(f)
        cols = ", ".join(fields + ["created_at", "updated_at"])
        placeholders = ", ".join(["?"] * (len(fields) + 2))
        cur = db().execute(
            f"INSERT INTO {RESOURCES[resource]['table']} ({cols}) "
            f"VALUES ({placeholders})",
            [cleaned[f] for f in fields] + [now, now],
        )
        db().commit()
        return jsonify(_row(resource, cur.lastrowid)), 201

    @app.get("/api/<resource>/<int:row_id>")
    def get_item(resource, row_id):
        if resource not in RESOURCES:
            return jsonify({"error": f"未知资源：{resource}"}), 404
        item = _row(resource, row_id)
        if item is None:
            return jsonify({"error": "记录不存在"}), 404
        return jsonify(item)

    @app.put("/api/<resource>/<int:row_id>")
    def update_item(resource, row_id):
        if resource not in RESOURCES:
            return jsonify({"error": f"未知资源：{resource}"}), 404
        if _row(resource, row_id) is None:
            return jsonify({"error": "记录不存在"}), 404
        try:
            cleaned = _validate(resource, request.get_json(silent=True), partial=True)
        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        if not cleaned:
            return jsonify({"error": "没有可更新的字段"}), 400
        now = datetime.now().isoformat(timespec="seconds")
        assignments = ", ".join(f"{f} = ?" for f in cleaned) + ", updated_at = ?"
        db().execute(
            f"UPDATE {RESOURCES[resource]['table']} SET {assignments} WHERE id = ?",
            list(cleaned.values()) + [now, row_id],
        )
        db().commit()
        return jsonify(_row(resource, row_id))

    @app.delete("/api/<resource>/<int:row_id>")
    def delete_item(resource, row_id):
        if resource not in RESOURCES:
            return jsonify({"error": f"未知资源：{resource}"}), 404
        if _row(resource, row_id) is None:
            return jsonify({"error": "记录不存在"}), 404
        db().execute(
            f"DELETE FROM {RESOURCES[resource]['table']} WHERE id = ?", (row_id,)
        )
        db().commit()
        return jsonify({"deleted": row_id})

    return app


if __name__ == "__main__":
    app = create_app()
    port = int(os.environ.get("PORT", "5001"))
    print(f"cat-care-backend running on http://127.0.0.1:{port}")
    print("API Key 从环境变量 CAT_CARE_API_KEY 读取，默认是演示 key。")
    app.run(host="127.0.0.1", port=port)
