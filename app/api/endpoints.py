from fastapi import APIRouter, HTTPException
from typing import List
from app.models.log import LogEntry, AnomalyReport
from app.services.processor import processor
from app.db.database import db

router = APIRouter()

@router.post("/logs", status_code=202)
async def ingest_log(log: LogEntry):
    await processor.add_log(log)
    return {"status": "accepted"}

@router.post("/logs/batch", status_code=202)
async def ingest_logs(logs: List[LogEntry]):
    for log in logs:
        await processor.add_log(log)
    return {"status": "accepted", "count": len(logs)}

@router.get("/logs")
def get_logs(limit: int = 100):
    logs = db.get_recent_logs(limit)
    return logs.to_dict(orient="records")

@router.get("/anomalies")
def get_anomalies(limit: int = 100):
    anomalies = db.get_anomalies(limit)
    return anomalies.to_dict(orient="records")
