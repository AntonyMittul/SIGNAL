from __future__ import annotations

import logging
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Article, Category, Source
from app.providers.gdelt import GdeltArticle, GdeltClient
from app.services.categorization import classify_article

logger = logging.getLogger(__name__)

CATEGORIES = (
    ("Artificial Intelligence", "artificial-intelligence"),
    ("Computer Science", "computer-science"),
    ("Software and Development", "software-development"),
    ("Technology", "technology"),
    ("Companies and Business", "companies-business"),
    ("Cybersecurity", "cybersecurity"),
)

DEFAULT_GDELT_QUERY = 'sourcelang:english ("artificial intelligence" OR "computer science" OR software OR developer OR programming OR cybersecurity OR technology OR startup OR "venture capital" OR semiconductor OR cloud)'


@dataclass(frozen=True, slots=True)
class IngestionResult:
    fetched: int
    inserted: int
    duplicates: int
    invalid: int
    irrelevant: int


def seed_categories(db: Session) -> dict[str, Category]:
    categories: dict[str, Category] = {}
    for name, slug in CATEGORIES:
        category = db.scalar(select(Category).where(Category.slug == slug))
        if category is None:
            category = Category(name=name, slug=slug)
            db.add(category)
            db.flush()
        categories[name] = category
    return categories


def get_or_create_source(db: Session, domain: str) -> Source:
    source = db.scalar(select(Source).where(Source.domain == domain))
    if source is None:
        source = Source(name=domain, domain=domain)
        db.add(source)
        db.flush()
    return source


def persist_article(db: Session, item: GdeltArticle, categories: dict[str, Category]) -> str:
    if db.scalar(select(Article.id).where(Article.normalized_url == item.normalized_url)):
        return "duplicate"
    category_name = classify_article(item.title, item.source_domain)
    if category_name is None:
        return "irrelevant"
    category = categories[category_name]
    source = get_or_create_source(db, item.source_domain)
    db.add(Article(
        title=item.title,
        url=item.url,
        normalized_url=item.normalized_url,
        source_name=source.name,
        source_domain=item.source_domain,
        image_url=item.image_url,
        language=item.language,
        source_country=item.source_country,
        discovered_at=item.discovered_at,
        category=category,
        source=source,
    ))
    return "inserted"


def ingest_query(db: Session, client: GdeltClient, query: str) -> IngestionResult:
    items = client.fetch(query)
    categories = seed_categories(db)
    inserted = duplicates = irrelevant = 0
    for item in items:
        result = persist_article(db, item, categories)
        if result == "inserted":
            inserted += 1
        elif result == "duplicate":
            duplicates += 1
        else:
            irrelevant += 1
    db.commit()
    return IngestionResult(fetched=len(items), inserted=inserted, duplicates=duplicates, invalid=0, irrelevant=irrelevant)
