"""Generic audit trail: one table, one write helper, one read endpoint.
Self-contained. To remove it, delete this file and the two audit lines in app/main.py.

    audit.record("claim-17", input_summary="CPT 99213, $120",
                 evidence=["note p.2: ..."], rule_or_model="rule:R4",
                 result="approve", confidence=0.92)
    audit.record("claim-17", reviewer="ish", reviewer_action="override: deny")

    GET /api/audit/claim-17  -> that record's history, oldest first

Always stored in the local SQLite file, whatever DATA_BACKEND is.
"""
import json

from fastapi import APIRouter

from app import db

SCHEMA = """
CREATE TABLE IF NOT EXISTS audit_log (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    record_id       TEXT NOT NULL,   -- the thing the decision is about
    input_summary   TEXT,            -- what the system was given
    evidence        TEXT,            -- JSON: what it read to decide
    rule_or_model   TEXT,            -- rule id, or model name + prompt version
    result          TEXT,            -- the decision
    confidence      REAL,            -- 0..1, NULL for deterministic rules
    reviewer        TEXT,            -- human who looked at it, if any
    reviewer_action TEXT,            -- approve / override / comment
    timestamp       TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS audit_log_record ON audit_log (record_id);
"""

router = APIRouter()


def init() -> None:
    with db.connect() as conn:
        conn.executescript(SCHEMA)


def record(record_id, input_summary=None, evidence=None, rule_or_model=None,
           result=None, confidence=None, reviewer=None, reviewer_action=None) -> int:
    """Append one audit row and return its id. Rows are never updated or deleted."""
    with db.connect() as conn:
        cur = conn.execute(
            "INSERT INTO audit_log (record_id, input_summary, evidence, rule_or_model,"
            " result, confidence, reviewer, reviewer_action) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (str(record_id), input_summary,
             None if evidence is None else json.dumps(evidence),
             rule_or_model, result, confidence, reviewer, reviewer_action),
        )
        return cur.lastrowid


def history(record_id) -> list[dict]:
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT * FROM audit_log WHERE record_id = ? ORDER BY id", (str(record_id),)
        ).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["evidence"] = json.loads(d["evidence"]) if d["evidence"] else None
        out.append(d)
    return out


@router.get("/api/audit/{record_id}")
def audit_history(record_id: str):
    return history(record_id)
