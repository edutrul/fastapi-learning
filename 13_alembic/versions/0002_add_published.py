"""add published column to notes"""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"  # goes after 0001


def upgrade():
    # server_default gives a value to the rows that already exist
    op.add_column(
        "notes", sa.Column("published", sa.Boolean(), server_default="false", nullable=False)
    )


def downgrade():
    op.drop_column("notes", "published")
