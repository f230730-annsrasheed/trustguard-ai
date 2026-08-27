import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from app.schemas.analysis import FeedbackRequest

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def store_feedback(payload: FeedbackRequest, database_path: str) -> datetime:
    path = Path(database_path)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    if path.parent != Path("."):
        path.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(UTC)
    with sqlite3.connect(path, timeout=3) as connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            analysis_id TEXT NOT NULL,
            usefulness TEXT NOT NULL CHECK(usefulness IN ('yes','no')),
            expected_risk TEXT NOT NULL CHECK(expected_risk IN ('too_low','reasonable','too_high')),
            current_risk_band TEXT NOT NULL CHECK(current_risk_band IN ('Low','Medium','High','Critical')),
            created_at TEXT NOT NULL,
            comment TEXT NOT NULL CHECK(length(comment) <= 500)
        )""")
        connection.execute("INSERT INTO feedback (analysis_id,usefulness,expected_risk,current_risk_band,created_at,comment) VALUES (?,?,?,?,?,?)", (str(payload.analysis_id), payload.usefulness, payload.expected_risk, payload.current_risk_band, timestamp.isoformat(), payload.comment))
    return timestamp
