from __future__ import annotations

import argparse
import logging
from datetime import datetime, timezone

from sqlalchemy import or_, select

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.models import Article, ArticleSummary
from app.services.content import acquire_content, fetched_timestamp
from app.services.summarization import GeminiSummarizer

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(description="Acquire article text and optionally generate Gemini summaries")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    settings = get_settings()
    summarizer = GeminiSummarizer(settings.gemini_api_key, settings.gemini_model) if settings.gemini_api_key else None

    with SessionLocal() as db:
        content_pending = Article.content_status.in_(["pending", "unavailable", "insufficient_content", "robots_disallowed"])
        if summarizer:
            selection = select(Article).outerjoin(ArticleSummary).where(
                or_(content_pending, ArticleSummary.id.is_(None), ArticleSummary.summary_status.in_(["pending", "failed"]))
            )
        else:
            selection = select(Article).where(content_pending)
        articles = db.scalars(selection.order_by(Article.discovered_at.desc()).limit(max(args.limit, 1))).all()
        for article in articles:
            result = acquire_content(article.url)
            article.content_status = result.status
            article.content_fetched_at = fetched_timestamp()
            if result.text:
                article.content_text = result.text
                if summarizer:
                    try:
                        payload = summarizer.summarize(article.title, result.text)
                        summary = article.summary or ArticleSummary(article_id=article.id)
                        summary.short_summary = payload.short_summary
                        summary.detailed_summary = payload.detailed_summary
                        summary.key_points = payload.key_points
                        summary.why_it_matters = payload.why_it_matters
                        summary.entities = payload.entities
                        summary.summary_status = "completed"
                        summary.model_name = settings.gemini_model
                        summary.generated_at = datetime.now(timezone.utc)
                        db.add(summary)
                    except Exception as exc:
                        logger.error("Gemini enrichment failed for article %s: %s", article.id, exc)
                        summary = article.summary or ArticleSummary(article_id=article.id)
                        summary.summary_status = "failed"
                        db.add(summary)
                else:
                    logger.info("Article %s content acquired; GEMINI_API_KEY is not configured", article.id)
            else:
                summary = article.summary or ArticleSummary(article_id=article.id)
                summary.summary_status = "unavailable"
                db.add(summary)
            db.commit()
            logger.info("Article %s: content=%s summary=%s", article.id, article.content_status, article.summary.summary_status if article.summary else "pending")


if __name__ == "__main__":
    main()
