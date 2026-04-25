# AI Log Analyzer Microservice

A high-throughput microservice for real-time log analysis using AI to detect anomalies.

## Architecture

- **FastAPI**: Provides a high-performance web interface for log ingestion and querying.
- **Async Batch Processor**: Ingested logs are put into an internal queue and processed in batches to optimize performance.
- **AI Service**: Uses LLMs (or a heuristic fallback) to analyze batches of logs and identify security or operational anomalies.
- **DuckDB**: An OLAP database used for fast storage and analytical queries on log data.

## Features

- **Real-time Ingestion**: Logs are accepted via REST API and processed asynchronously.
- **AI-Powered Analysis**: Error patterns and anomalies are classified using AI.
- **Fast Analytics**: DuckDB allows for high-performance queries on massive log datasets.
- **Scalability**: The service is designed to be stateless (with the exception of the database), allowing for horizontal scaling.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set environment variables (optional):
   ```bash
   export LLM_API_KEY="your-api-key"
   export LLM_API_URL="https://api.openai.com/v1/chat/completions"
   ```

3. Run the application:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

## API Endpoints

- `POST /logs`: Ingest a single log entry.
- `POST /logs/batch`: Ingest a list of log entries.
- `GET /logs`: Retrieve recent logs.
- `GET /anomalies`: Retrieve detected anomalies.

## Horizontal Scaling

To scale this service horizontally in a production environment:

1. **Centralized Database**: Replace the local DuckDB file (`logs.db`) with a centralized OLAP database like ClickHouse or a managed DuckDB instance (MotherDuck). Update `app/db/database.py` to connect to the remote instance.
2. **Distributed Queue**: For higher reliability and to prevent data loss on service restarts, replace the internal `asyncio.Queue` in `app/services/processor.py` with a distributed message broker like Redis, RabbitMQ, or Kafka.
3. **Load Balancing**: Deploy multiple instances of the service behind a load balancer (e.g., NGINX, AWS ALB).
