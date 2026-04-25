import httpx
import os
import json
from typing import Optional, List
from app.models.log import LogEntry, AnomalyReport
from datetime import datetime

class AIService:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("LLM_API_KEY")
        self.api_url = os.getenv("LLM_API_URL", "https://api.openai.com/v1/chat/completions")

    async def analyze_logs(self, logs: List[LogEntry], log_ids: List[str]) -> List[AnomalyReport]:
        if not logs:
            return []

        # If no API key, use a mock/heuristic analysis for demonstration
        if not self.api_key:
            return self._mock_analyze_logs(logs, log_ids)

        # Realistic implementation would call an LLM API
        prompt = self._build_prompt(logs, log_ids)

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.api_url,
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    json={
                        "model": "gpt-4",
                        "messages": [{"role": "user", "content": prompt}],
                        "response_format": {"type": "json_object"}
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
                return self._parse_llm_response(result, logs, log_ids)
        except Exception as e:
            print(f"Error calling LLM: {e}")
            return self._mock_analyze_logs(logs, log_ids)

    def _build_prompt(self, logs: List[LogEntry], log_ids: List[str]) -> str:
        logs_str = "\n".join([f"[{log_ids[i]}] [{l.timestamp}] {l.level}: {l.message}" for i, l in enumerate(logs)])
        return f"""
        Analyze the following logs and detect any anomalies or error patterns.
        Return the result as a JSON object with a key 'anomalies' containing a list of objects.
        Each object should have: log_id (string), severity (LOW, MEDIUM, HIGH), category, description, suggested_action.

        Logs:
        {logs_str}
        """

    def _mock_analyze_logs(self, logs: List[LogEntry], log_ids: List[str]) -> List[AnomalyReport]:
        anomalies = []
        for i, log in enumerate(logs):
            if "ERROR" in log.level.upper() or "CRITICAL" in log.level.upper() or "EXCEPTION" in log.message.upper():
                anomalies.append(AnomalyReport(
                    log_id=log_ids[i],
                    timestamp=log.timestamp,
                    severity="HIGH" if "CRITICAL" in log.level.upper() else "MEDIUM",
                    category="Error Pattern",
                    description=f"Detected error pattern: {log.message[:100]}",
                    suggested_action="Investigate the log source and message for potential issues."
                ))
        return anomalies

    def _parse_llm_response(self, response: dict, logs: List[LogEntry], log_ids: List[str]) -> List[AnomalyReport]:
        # This is a simplified parser
        try:
            content = json.loads(response['choices'][0]['message']['content'])
            anomalies = []
            id_to_log = {log_ids[i]: logs[i] for i in range(len(logs))}
            for item in content.get('anomalies', []):
                l_id = item.get('log_id')
                if l_id in id_to_log:
                    log = id_to_log[l_id]
                    anomalies.append(AnomalyReport(
                        log_id=l_id,
                        timestamp=log.timestamp,
                        severity=item.get('severity', 'MEDIUM'),
                        category=item.get('category', 'Anomaly'),
                        description=item.get('description', ''),
                        suggested_action=item.get('suggested_action')
                    ))
            return anomalies
        except Exception:
            return self._mock_analyze_logs(logs)

ai_service = AIService()
