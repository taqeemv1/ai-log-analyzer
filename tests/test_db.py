import pytest
from app.db.database import Database
from app.models.log import LogEntry, AnomalyReport
from datetime import datetime
import os

@pytest.fixture
def db():
    test_db_path = "test_logs.db"
    if os.path.exists(test_db_path):
        os.remove(test_db_path)
    database = Database(test_db_path)
    yield database
    if os.path.exists(test_db_path):
        os.remove(test_db_path)

def test_insert_and_query_log(db):
    entry = LogEntry(
        level="INFO",
        message="Test message",
        source="test_source",
        metadata={"key": "value"}
    )
    log_id = db.insert_log(entry)
    assert log_id is not None

    logs = db.get_recent_logs()
    assert len(logs) == 1
    assert logs.iloc[0]['message'] == "Test message"
    assert logs.iloc[0]['level'] == "INFO"

from datetime import datetime, timezone

def test_insert_and_query_anomaly(db):
    report = AnomalyReport(
        log_id="some-id",
        timestamp=datetime.now(timezone.utc),
        severity="HIGH",
        category="Error Pattern",
        description="Found a suspicious error pattern",
        suggested_action="Check database connectivity"
    )
    db.insert_anomaly(report)

    anomalies = db.get_anomalies()
    assert len(anomalies) == 1
    assert anomalies.iloc[0]['severity'] == "HIGH"
    assert anomalies.iloc[0]['category'] == "Error Pattern"
