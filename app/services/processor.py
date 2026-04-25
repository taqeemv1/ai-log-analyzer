import asyncio
from typing import List, Optional
from app.models.log import LogEntry, AnomalyReport
from app.db.database import db
from app.services.ai_service import ai_service

class LogProcessor:
    def __init__(self, batch_size: int = 10, interval: float = 5.0):
        self.queue = asyncio.Queue()
        self.batch_size = batch_size
        self.interval = interval
        self.worker_task: Optional[asyncio.Task] = None

    async def add_log(self, entry: LogEntry):
        await self.queue.put(entry)

    def start(self):
        if self.worker_task is None:
            self.worker_task = asyncio.create_task(self._worker())

    async def stop(self):
        if self.worker_task:
            self.worker_task.cancel()
            try:
                await self.worker_task
            except asyncio.CancelledError:
                pass
            self.worker_task = None

    async def _worker(self):
        while True:
            batch = []
            try:
                # Wait for at least one item
                item = await self.queue.get()
                batch.append(item)

                # Try to fill the batch or wait until interval expires
                start_time = asyncio.get_event_loop().time()
                while len(batch) < self.batch_size:
                    wait_time = self.interval - (asyncio.get_event_loop().time() - start_time)
                    if wait_time <= 0:
                        break
                    try:
                        item = await asyncio.wait_for(self.queue.get(), timeout=wait_time)
                        batch.append(item)
                    except asyncio.TimeoutError:
                        break

                if batch:
                    await self._process_batch(batch)
            except Exception as e:
                print(f"Error in processor worker: {e}")
                await asyncio.sleep(1)

    async def _process_batch(self, batch: List[LogEntry]):
        log_ids = []
        for entry in batch:
            log_id = db.insert_log(entry)
            log_ids.append(log_id)

        # Analyze the batch for anomalies
        anomalies = await ai_service.analyze_logs(batch, log_ids)

        for anomaly in anomalies:
            if anomaly.log_id:
                db.insert_anomaly(anomaly)

processor = LogProcessor()
