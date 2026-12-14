from datetime import datetime

from pydantic import BaseModel, ConfigDict, HttpUrl

from app.schemas.category import CategoryRead


class ArticleListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    url: HttpUrl
    image_url: HttpUrl | None = None
    source_name: str | None = None
    source_domain: str | None = None
    discovered_at: datetime | None = None
    category: CategoryRead | None = None
    short_summary: str | None = None


class ArticleDetail(ArticleListItem):
    published_at: datetime | None = None
    language: str | None = None
    source_country: str | None = None
    content_status: str = "pending"
    detailed_summary: str | None = None
    key_points: list[str] | None = None
    why_it_matters: str | None = None
    entities: list[str] | None = None
    summary_status: str = "pending"
