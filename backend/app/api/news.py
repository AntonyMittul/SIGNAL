from math import ceil

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.models import Article, Category, Source
from app.schemas.article import ArticleDetail, ArticleListItem
from app.schemas.category import CategoryRead

router = APIRouter(prefix="/api", tags=["news"])
ACTIVE_CATEGORY_SLUGS = (
    "artificial-intelligence",
    "computer-science",
    "software-development",
    "technology",
    "companies-business",
    "cybersecurity",
)


def article_item(article: Article) -> ArticleListItem:
    return ArticleListItem(
        id=article.id,
        title=article.title,
        url=article.url,
        image_url=article.image_url or None,
        source_name=article.source_name,
        source_domain=article.source_domain,
        discovered_at=article.discovered_at,
        category=article.category,
        short_summary=article.summary.short_summary if article.summary else None,
    )


def article_detail(article: Article) -> ArticleDetail:
    return ArticleDetail(
        **article_item(article).model_dump(),
        published_at=article.published_at,
        language=article.language,
        source_country=article.source_country,
        content_status=article.content_status,
        detailed_summary=article.summary.detailed_summary if article.summary else None,
        key_points=article.summary.key_points if article.summary else None,
        why_it_matters=article.summary.why_it_matters if article.summary else None,
        entities=article.summary.entities if article.summary else None,
        summary_status=article.summary.summary_status if article.summary else "pending",
    )


def filtered_query(category: str | None, source: str | None, search: str | None):
    conditions = [Article.language == "English"]
    if category:
        conditions.append(Category.slug == category)
    if source:
        conditions.append(Article.source_domain == source)
    if search:
        pattern = f"%{search.strip()}%"
        conditions.append(or_(Article.title.ilike(pattern), Article.source_domain.ilike(pattern)))
    return conditions


@router.get("/news")
def list_news(
    page: int = Query(1, ge=1),
    limit: int = Query(12, ge=1, le=50),
    category: str | None = None,
    source: str | None = None,
    search: str | None = None,
    sort: str = Query("newest", pattern="^(newest|oldest)$"),
    db: Session = Depends(get_db),
) -> dict:
    conditions = filtered_query(category, source, search)
    total = db.scalar(select(func.count(Article.id)).join(Article.category, isouter=True).where(*conditions)) or 0
    order = Article.discovered_at.asc() if sort == "oldest" else Article.discovered_at.desc()
    rows = db.scalars(
        select(Article)
        .options(joinedload(Article.category), joinedload(Article.summary))
        .join(Article.category, isouter=True)
        .where(*conditions)
        .order_by(order, Article.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
    ).unique().all()
    return {"items": [article_item(row) for row in rows], "page": page, "limit": limit, "total": total, "pages": ceil(total / limit) if total else 0}


@router.get("/news/{article_id}", response_model=ArticleDetail)
def get_news(article_id: int, db: Session = Depends(get_db)) -> ArticleDetail:
    article = db.scalar(
        select(Article)
        .options(joinedload(Article.category), joinedload(Article.summary))
        .where(Article.id == article_id, Article.language == "English")
    )
    if article is None:
        raise HTTPException(status_code=404, detail="Article not found")
    return article_detail(article)


@router.get("/categories", response_model=list[CategoryRead])
def list_categories(db: Session = Depends(get_db)) -> list[Category]:
    return db.scalars(select(Category).where(Category.slug.in_(ACTIVE_CATEGORY_SLUGS)).order_by(Category.name)).all()


@router.get("/sources")
def list_sources(db: Session = Depends(get_db)) -> list[dict[str, str | int]]:
    sources = db.scalars(select(Source).order_by(Source.name)).all()
    return [{"id": source.id, "name": source.name, "domain": source.domain} for source in sources]


@router.get("/search")
def search_news(q: str = Query(..., min_length=2), db: Session = Depends(get_db)) -> dict:
    return list_news(page=1, limit=20, search=q, db=db)


@router.get("/trending")
def trending_news(db: Session = Depends(get_db)) -> dict:
    # Until engagement data exists, trending is an explicitly documented recent-coverage proxy.
    result = list_news(page=1, limit=3, db=db)
    result["ranking"] = "Most recently discovered coverage; engagement data is not available yet."
    return result
