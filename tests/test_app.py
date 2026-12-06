"""Run:  .venv/bin/pip install -r requirements-dev.txt && .venv/bin/pytest"""
import json

from app import audit, config


def test_health(client):
    body = client.get("/health").json()
    assert body["status"] == "ok"
    assert body["data_backend"] == "sqlite"


def test_seed_rows_are_served(client):
    seed = json.loads(config.SEED_PATH.read_text())["items"]
    items = client.get("/api/items").json()
    assert [i["name"] for i in items] == [s["name"] for s in seed]


def test_audit_history_round_trip(client):
    audit.record("rec-1", input_summary="in", evidence=["page 2"], rule_or_model="rule:R1",
                 result="approve", confidence=0.9)
    audit.record("rec-1", reviewer="tester", reviewer_action="override")
    audit.record("rec-2", result="deny")
    rows = client.get("/api/audit/rec-1").json()
    assert [r["result"] for r in rows] == ["approve", None]
    assert rows[0]["evidence"] == ["page 2"]
    assert rows[1]["reviewer_action"] == "override"


def test_snowflake_check_degrades_without_credentials(client, monkeypatch):
    monkeypatch.setattr(config, "SNOWFLAKE_ACCOUNT", "")
    assert client.get("/api/snowflake-check").json()["available"] is False
