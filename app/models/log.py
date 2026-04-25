from pydantic import BaseModel, Field
from datetime import datetime, timezone
from typing import Optional, Dict, Any

class LogEntry(BaseModel):
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    level: str
    message: str
    source: str
    metadata: Optional[Dict[str, Any]] = None

class AnomalyReport(BaseModel):
    log_id: str
    timestamp: datetime
    severity: str
    category: str
    description: str
    suggested_action: Optional[str] = None
