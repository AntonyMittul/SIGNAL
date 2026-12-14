"""Add article content acquisition fields.

Revision ID: 002_content_acquisition
Revises: 001_initial_schema
"""

from alembic import op
import sqlalchemy as sa

revision = "002_content_acquisition"
down_revision = "001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("articles", sa.Column("content_text", sa.Text(), nullable=True))
    op.add_column("articles", sa.Column("content_status", sa.String(length=32), server_default="pending", nullable=False))
    op.add_column("articles", sa.Column("content_fetched_at", sa.DateTime(timezone=True), nullable=True))
    op.create_index("ix_articles_content_status", "articles", ["content_status"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_articles_content_status", table_name="articles")
    op.drop_column("articles", "content_fetched_at")
    op.drop_column("articles", "content_status")
    op.drop_column("articles", "content_text")
