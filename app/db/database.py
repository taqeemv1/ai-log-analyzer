import duckdb
import json
from app.models.log import LogEntry, AnomalyReport
from datetime import datetime
import uuid

class Database:
    def __init__(self, db_path: str = "logs.db"):
        self.conn = duckdb.connect(db_path)
        self._init_db()

    def _init_db(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id VARCHAR PRIMARY KEY,
                timestamp TIMESTAMP,
                level VARCHAR,
                message VARCHAR,
                source VARCHAR,
                metadata JSON
            )
        """)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS anomalies (
                log_id VARCHAR,
                timestamp TIMESTAMP,
                severity VARCHAR,
                category VARCHAR,
                description VARCHAR,
                suggested_action VARCHAR
            )
        """)

    def insert_log(self, entry: LogEntry) -> str:
        log_id = str(uuid.uuid4())
        metadata_json = json.dumps(entry.metadata) if entry.metadata else None
        self.conn.execute(
            "INSERT INTO logs VALUES (?, ?, ?, ?, ?, ?)",
            (log_id, entry.timestamp, entry.level, entry.message, entry.source, metadata_json)
        )
        return log_id

    def insert_anomaly(self, report: AnomalyReport):
        self.conn.execute(
            "INSERT INTO anomalies VALUES (?, ?, ?, ?, ?, ?)",
            (report.log_id, report.timestamp, report.severity, report.category, report.description, report.suggested_action)
        )

    def get_recent_logs(self, limit: int = 100):
        return self.conn.execute("SELECT * FROM logs ORDER BY timestamp DESC LIMIT ?", (limit,)).df()

    def get_anomalies(self, limit: int = 100):
        return self.conn.execute("SELECT * FROM anomalies ORDER BY timestamp DESC LIMIT ?", (limit,)).df()

db = Database()
