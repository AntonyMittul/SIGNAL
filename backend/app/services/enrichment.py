from __future__ import annotations

import logging
from datetime import datetime, timezone

from sqlalchemy import or_, select

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.models import Article, ArticleSummary
from app.services.content import ContentResult, acquire_content, fetched_timestamp
from app.services.summarization import GeminiSummarizer

logger = logging.getLogger(__name__)


def fallback_summary(article: Article, content_status: str) -> tuple[str, str, list[str], str, list[str]]:
    source = article.source_name or article.source_domain or "the publisher"
    detail = (
        f"**{source}** reported this development: **{article.title}**. "
        "The publisher’s full article text was not available to SIGNAL, so this concise overview is based on the verified headline and source metadata."
    )
    points = [
        f"The report concerns **{article.title}**.",
        f"The information was published by **{source}**.",
        f"Full source text could not be retrieved ({content_status.replace('_', ' ')}).",
    ]
    why = "The source article remains the best place to review the complete context, details, and supporting evidence behind this report."
    return detail, f"{article.title} — reported by {source}.", points, why, []


def enrich_pending(limit: int = 10) -> int:
    settings = get_settings()
    summarizer = GeminiSummarizer(settings.gemini_api_key, settings.gemini_model) if settings.gemini_api_key else None
    content_pending = Article.content_status.in_(["pending", "unavailable", "insufficient_content", "robots_disallowed", "access_restricted"])

    processed = 0
    with SessionLocal() as db:
        selection = select(Article).outerjoin(ArticleSummary).where(
            or_(content_pending, ArticleSummary.id.is_(None), ArticleSummary.summary_status.in_(["pending", "failed"]))
        )
        articles = db.scalars(selection.order_by(Article.discovered_at.desc()).limit(max(limit, 1))).all()
        for article in articles:
            try:
                result = acquire_content(article.url)
            except Exception as exc:
                logger.warning("Content retrieval failed for article %s: %s", article.id, exc)
                result = ContentResult(None, "unavailable")
            article.content_status = result.status
            article.content_fetched_at = fetched_timestamp()
            if result.text:
                article.content_text = result.text

            summary = article.summary or ArticleSummary(article_id=article.id)
            try:
                if summarizer:
                    source_text = result.text or (
                        f"Headline: {article.title}\n"
                        f"Publisher: {article.source_name or article.source_domain or 'Unknown'}\n"
                        f"Full article text unavailable; retrieval status: {result.status}. Do not invent details beyond this information."
                    )
                    payload = summarizer.summarize(article.title, source_text)
                    summary.summary_status = "completed"
                    summary.model_name = settings.gemini_model
                else:
                    payload_values = fallback_summary(article, result.status)
                    payload = None
                    summary.summary_status = "fallback"
                    summary.model_name = "signal-fallback"

                if payload:
                    summary.short_summary = payload.short_summary
                    summary.detailed_summary = payload.detailed_summary
                    summary.key_points = payload.key_points
                    summary.why_it_matters = payload.why_it_matters
                    summary.entities = payload.entities
                else:
                    summary.detailed_summary, summary.short_summary, summary.key_points, summary.why_it_matters, summary.entities = payload_values
                summary.generated_at = datetime.now(timezone.utc)
                db.add(summary)
            except Exception as exc:
                logger.error("Summary generation failed for article %s: %s", article.id, exc)
                summary.detailed_summary, summary.short_summary, summary.key_points, summary.why_it_matters, summary.entities = fallback_summary(article, result.status)
                summary.summary_status = "fallback"
                summary.model_name = "signal-fallback"
                summary.generated_at = datetime.now(timezone.utc)
                db.add(summary)

            db.commit()
            processed += 1
            logger.info("Article %s: content=%s summary=%s", article.id, article.content_status, summary.summary_status)
    return processed
