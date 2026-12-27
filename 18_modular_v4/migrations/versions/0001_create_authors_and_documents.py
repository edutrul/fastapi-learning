"""create authors and documents"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None  # the first one


def upgrade():
    # Authors first, because documents points to it
    op.create_table(
        "v4_authors",
        # This is like writing in SQL: id SERIAL PRIMARY KEY
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False),
    )
    op.create_table(
        "v4_documents",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("content", sa.String(), nullable=False),
        sa.Column("author_id", sa.Integer(), sa.ForeignKey("v4_authors.id"), nullable=True),
    )


def downgrade():
    op.drop_table("v4_documents")
    op.drop_table("v4_authors")
