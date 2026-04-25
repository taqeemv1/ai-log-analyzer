import pytest
import asyncio
from app.services.processor import LogProcessor
from app.models.log import LogEntry
from app.db.database import Database
import os

@pytest.mark.asyncio
async def test_processor_batching():
    test_db_path = "test_processor.db"
    if os.path.exists(test_db_path):
        os.remove(test_db_path)

    # We need to monkeypatch the global db in processor or pass it in.
    # For simplicity, let's just use the global one but point it to test file.
    import app.services.processor as proc
    import app.db.database as db_module

    original_db = proc.db
    test_db = Database(test_db_path)
    proc.db = test_db

    processor = LogProcessor(batch_size=2, interval=0.1)
    processor.start()

    try:
        await processor.add_log(LogEntry(level="INFO", message="Normal", source="test"))
        await processor.add_log(LogEntry(level="ERROR", message="Bad", source="test"))

        # Wait for processing
        await asyncio.sleep(0.5)

        logs = test_db.get_recent_logs()
        assert len(logs) >= 2

        anomalies = test_db.get_anomalies()
        assert len(anomalies) >= 1
    finally:
        await processor.stop()
        proc.db = original_db
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
