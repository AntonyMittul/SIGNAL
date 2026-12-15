import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.news import router as news_router
from app.api.auth import router as auth_router
from app.core.config import get_settings
from app.services.scheduler import interval_seconds, run_ingestion_cycle

settings = get_settings()

logger = logging.getLogger(__name__)


async def ingestion_loop():
    if settings.ingestion_on_startup:
        await asyncio.to_thread(run_ingestion_cycle)
    while True:
        await asyncio.sleep(interval_seconds())
        await asyncio.to_thread(run_ingestion_cycle)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    task = asyncio.create_task(ingestion_loop())
    logger.info("Scheduled news refresh enabled every %.1f hours", settings.ingestion_interval_hours)
    try:
        yield
    finally:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)


app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)
app.include_router(news_router)
app.include_router(auth_router)


@app.get("/", tags=["system"])
def root() -> dict[str, str]:
    return {"service": "signal-api", "status": "ok"}


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "signal-api"}
