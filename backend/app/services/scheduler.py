from __future__ import annotations

import logging
from datetime import timedelta

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.providers.gdelt import GdeltClient, GdeltError
from app.services.ingestion import DEFAULT_GDELT_QUERY, ingest_query
from app.services.enrichment import enrich_pending

logger = logging.getLogger(__name__)


def run_ingestion_cycle() -> None:
    settings = get_settings()
    client = GdeltClient(settings.gdelt_api_url, settings.gdelt_max_records, settings.gdelt_timespan, settings.gdelt_request_interval)
    try:
        with SessionLocal() as db:
            result = ingest_query(db, client, DEFAULT_GDELT_QUERY)
            logger.info("Scheduled ingestion complete: %s", result)
        try:
            processed = enrich_pending(10)
            logger.info("Scheduled enrichment complete: %s article(s)", processed)
        except Exception:
            logger.exception("Scheduled enrichment failed; the next refresh will retry pending articles")
    except GdeltError as exc:
        logger.warning("Scheduled GDELT refresh skipped: %s", exc)
    finally:
        client.close()


def interval_seconds() -> float:
    return max(get_settings().ingestion_interval_hours, 0.25) * timedelta(hours=1).total_seconds()
