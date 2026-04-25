import pytest
from app.services.ai_service import AIService
from app.models.log import LogEntry
from datetime import datetime

@pytest.mark.asyncio
async def test_mock_analyze_logs():
    service = AIService(api_key=None)
    logs = [
        LogEntry(level="INFO", message="Normal operation", source="sys"),
        LogEntry(level="ERROR", message="Database connection failed", source="db"),
        LogEntry(level="CRITICAL", message="Out of memory", source="sys")
    ]
    log_ids = ["id1", "id2", "id3"]

    anomalies = await service.analyze_logs(logs, log_ids)

    assert len(anomalies) == 2
    assert anomalies[0].severity == "MEDIUM"
    assert "Database connection failed" in anomalies[0].description
    assert anomalies[1].severity == "HIGH"
    assert "Out of memory" in anomalies[1].description

@pytest.mark.asyncio
async def test_analyze_no_logs():
    service = AIService(api_key=None)
    anomalies = await service.analyze_logs([], [])
    assert anomalies == []
