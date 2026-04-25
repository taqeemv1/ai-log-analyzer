from fastapi import FastAPI
from app.api.endpoints import router
from app.services.processor import processor
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start the processor background worker
    processor.start()
    yield
    # Stop the processor background worker
    await processor.stop()

app = FastAPI(title="AI Log Analyzer", lifespan=lifespan)

app.include_router(router)

@app.get("/")
def read_root():
    return {"message": "AI Log Analyzer is running"}
