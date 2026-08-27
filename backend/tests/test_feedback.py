import sqlite3
from uuid import uuid4

from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import app


def test_feedback_stores_metadata_without_raw_conversation(tmp_path):
    database = tmp_path / "feedback.sqlite3"
    app.dependency_overrides[get_settings] = lambda: Settings(qwen_api_key="", feedback_database_path=str(database))
    try:
        response = TestClient(app).post("/api/v1/feedback", json={"analysis_id":str(uuid4()),"usefulness":"yes","expected_risk":"reasonable","current_risk_band":"Low","comment":"Clear and calm."})
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 200
    with sqlite3.connect(database) as connection:
        columns = {row[1] for row in connection.execute("PRAGMA table_info(feedback)")}
        row = connection.execute("SELECT usefulness, expected_risk, current_risk_band, comment FROM feedback").fetchone()
    assert "conversation" not in columns and "raw_text" not in columns
    assert row == ("yes", "reasonable", "Low", "Clear and calm.")


def test_feedback_validation_rejects_invalid_and_oversized_values():
    client = TestClient(app)
    base={"analysis_id":str(uuid4()),"usefulness":"yes","expected_risk":"reasonable","current_risk_band":"Low","comment":"x"}
    assert client.post("/api/v1/feedback",json={**base,"usefulness":"maybe"}).status_code==422
    assert client.post("/api/v1/feedback",json={**base,"comment":"x"*501}).status_code==422
    assert client.post("/api/v1/feedback",json={**base,"comment":"bad\u0000value"}).status_code==422
