import httpx
import asyncio
import random
import time

async def simulate_logs():
    async with httpx.AsyncClient() as client:
        # 1. Check root
        res = await client.get("http://localhost:8000/")
        print(f"Root check: {res.json()}")

        # 2. Ingest some logs
        levels = ["INFO", "DEBUG", "ERROR", "CRITICAL"]
        messages = [
            "User logged in",
            "Database connection established",
            "Failed to parse request",
            "Null pointer exception in worker thread",
            "Disk space low",
            "API request timeout"
        ]

        print("Ingesting logs...")
        for i in range(15):
            level = random.choice(levels)
            message = random.choice(messages)
            if "ERROR" in message or "timeout" in message or "Failed" in message or "exception" in message:
                level = "ERROR" if random.random() > 0.5 else "CRITICAL"

            log_data = {
                "level": level,
                "message": message,
                "source": f"service-{random.randint(1, 3)}",
                "metadata": {"request_id": f"req-{i}"}
            }
            await client.post("http://localhost:8000/logs", json=log_data)

        print("Waiting for processing (batching)...")
        await asyncio.sleep(7) # Wait longer than the default 5s interval

        # 3. Verify logs
        res = await client.get("http://localhost:8000/logs?limit=20")
        logs = res.json()
        print(f"Retrieved {len(logs)} logs.")

        # 4. Verify anomalies
        res = await client.get("http://localhost:8000/anomalies")
        anomalies = res.json()
        print(f"Retrieved {len(anomalies)} anomalies.")
        for a in anomalies:
            print(f"Anomaly: {a['severity']} - {a['description']}")

if __name__ == "__main__":
    asyncio.run(simulate_logs())
