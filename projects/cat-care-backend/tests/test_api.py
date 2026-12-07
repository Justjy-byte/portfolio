"""cat-care-backend 的 pytest 测试。

每个测试用临时 SQLite 文件建一个全新的 app，不碰开发用的数据库。
覆盖：增删改查、分页、401 无 key、400 坏输入、404 查不到。
"""
import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402

API_KEY = "test-key-123"
FEEDING = {"date": "2026-12-07", "time": "08:00", "food": "猫粮", "amount": 40}
WEIGHT = {"date": "2026-12-07", "kg": 3.8}
VACCINE = {"name": "狂犬疫苗", "date": "2026-12-27", "status": "todo", "note": "到期前一周提醒"}
HEALTH = {"date": "2026-12-07", "appetite": "好", "energy": "好", "litter": "正常", "note": ""}


@pytest.fixture
def client():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    app = create_app(db_path=path, api_key=API_KEY)
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c
    os.unlink(path)


def auth():
    return {"X-API-Key": API_KEY}


def test_health_no_auth_needed(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json["status"] == "ok"


def test_index_no_auth_needed(client):
    r = client.get("/")
    assert r.status_code == 200
    assert r.json["service"] == "cat-care-backend"


def test_unauthorized_without_key(client):
    assert client.get("/api/feedings").status_code == 401
    assert client.post("/api/feedings", json=FEEDING).status_code == 401


def test_unauthorized_with_wrong_key(client):
    r = client.get("/api/feedings", headers={"X-API-Key": "wrong"})
    assert r.status_code == 401
    assert "error" in r.json


def test_create_and_get_feeding(client):
    r = client.post("/api/feedings", json=FEEDING, headers=auth())
    assert r.status_code == 201
    assert r.json["food"] == "猫粮"
    assert r.json["amount"] == 40
    assert "id" in r.json and "created_at" in r.json

    r = client.get(f"/api/feedings/{r.json['id']}", headers=auth())
    assert r.status_code == 200
    assert r.json["time"] == "08:00"


def test_create_all_four_resources(client):
    cases = [
        ("/api/feedings", FEEDING),
        ("/api/weights", WEIGHT),
        ("/api/vaccines", VACCINE),
        ("/api/health", HEALTH),
    ]
    for url, payload in cases:
        r = client.post(url, json=payload, headers=auth())
        assert r.status_code == 201, (url, r.json)


def test_list_pagination(client):
    for i in range(5):
        client.post("/api/feedings", json={**FEEDING, "time": f"0{i}:00"}, headers=auth())
    r = client.get("/api/feedings?page=1&page_size=2", headers=auth())
    assert r.status_code == 200
    assert r.json["total"] == 5
    assert r.json["page"] == 1
    assert r.json["page_size"] == 2
    assert r.json["total_pages"] == 3
    assert len(r.json["items"]) == 2
    r = client.get("/api/feedings?page=3&page_size=2", headers=auth())
    assert len(r.json["items"]) == 1


def test_list_empty(client):
    r = client.get("/api/weights", headers=auth())
    assert r.status_code == 200
    assert r.json["items"] == [] and r.json["total"] == 0


def test_update_feeding(client):
    r = client.post("/api/feedings", json=FEEDING, headers=auth())
    rid = r.json["id"]
    r = client.put(f"/api/feedings/{rid}", json={"amount": 60}, headers=auth())
    assert r.status_code == 200
    assert r.json["amount"] == 60
    assert r.json["food"] == "猫粮"  # 没改的字段保持原值


def test_delete_feeding(client):
    r = client.post("/api/feedings", json=FEEDING, headers=auth())
    rid = r.json["id"]
    r = client.delete(f"/api/feedings/{rid}", headers=auth())
    assert r.status_code == 200
    assert r.json["deleted"] == rid
    assert client.get(f"/api/feedings/{rid}", headers=auth()).status_code == 404


def test_bad_input_returns_400(client):
    # 缺必填字段
    r = client.post("/api/feedings", json={"date": "2026-12-07"}, headers=auth())
    assert r.status_code == 400
    # 日期格式不对
    r = client.post("/api/feedings", json={**FEEDING, "date": "12/07/2026"}, headers=auth())
    assert r.status_code == 400
    # 数量不是数字
    r = client.post("/api/feedings", json={**FEEDING, "amount": "很多"}, headers=auth())
    assert r.status_code == 400
    # 未知字段
    r = client.post("/api/feedings", json={**FEEDING, "cat": "团团"}, headers=auth())
    assert r.status_code == 400


def test_not_found_returns_404(client):
    assert client.get("/api/feedings/9999", headers=auth()).status_code == 404
    assert client.put("/api/feedings/9999", json={"amount": 10}, headers=auth()).status_code == 404
    assert client.delete("/api/feedings/9999", headers=auth()).status_code == 404
    assert client.get("/api/unknown", headers=auth()).status_code == 404


def test_vaccine_defaults(client):
    # status / note 没填时用默认值
    r = client.post("/api/vaccines", json={"name": "体内驱虫", "date": "2026-12-20"}, headers=auth())
    assert r.status_code == 201
    assert r.json["status"] == "todo"
    assert r.json["note"] == ""
