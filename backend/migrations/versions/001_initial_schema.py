"""Create the initial SIGNAL news schema.

Revision ID: 001_initial_schema
"""

from alembic import op
import sqlalchemy as sa

revision = "001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "categories",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("name"),
        sa.UniqueConstraint("slug"),
    )
    op.create_index("ix_categories_name", "categories", ["name"], unique=False)
    op.create_index("ix_categories_slug", "categories", ["slug"], unique=False)
    op.create_table(
        "sources",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("domain", sa.String(length=255), nullable=False),
        sa.Column("source_type", sa.String(length=40), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("domain"),
    )
    op.create_index("ix_sources_domain", "sources", ["domain"], unique=False)
    op.create_table(
        "articles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("normalized_url", sa.Text(), nullable=False),
        sa.Column("source_name", sa.String(length=160)),
        sa.Column("source_domain", sa.String(length=255)),
        sa.Column("image_url", sa.Text()),
        sa.Column("language", sa.String(length=16)),
        sa.Column("source_country", sa.String(length=8)),
        sa.Column("published_at", sa.DateTime(timezone=True)),
        sa.Column("discovered_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("category_id", sa.Integer(), sa.ForeignKey("categories.id")),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
        sa.UniqueConstraint("normalized_url"),
    )
    for name, column in (("ix_articles_discovered_at", "discovered_at"), ("ix_articles_source_domain", "source_domain"), ("ix_articles_category_id", "category_id"), ("ix_articles_source_id", "source_id")):
        op.create_index(name, "articles", [column], unique=False)
    op.create_table(
        "article_summaries",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("article_id", sa.Integer(), sa.ForeignKey("articles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("short_summary", sa.Text()),
        sa.Column("detailed_summary", sa.Text()),
        sa.Column("key_points", sa.JSON()),
        sa.Column("why_it_matters", sa.Text()),
        sa.Column("entities", sa.JSON()),
        sa.Column("summary_status", sa.String(length=32), nullable=False),
        sa.Column("model_name", sa.String(length=120)),
        sa.Column("generated_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("article_id"),
    )
    op.create_index("ix_article_summaries_summary_status", "article_summaries", ["summary_status"], unique=False)


def downgrade() -> None:
    op.drop_table("article_summaries")
    for name in ("ix_articles_source_id", "ix_articles_category_id", "ix_articles_source_domain", "ix_articles_discovered_at"):
        op.drop_index(name, table_name="articles")
    op.drop_table("articles")
    op.drop_index("ix_sources_domain", table_name="sources")
    op.drop_table("sources")
    op.drop_index("ix_categories_slug", table_name="categories")
    op.drop_index("ix_categories_name", table_name="categories")
    op.drop_table("categories")
