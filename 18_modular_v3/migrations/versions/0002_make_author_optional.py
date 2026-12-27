"""make the author of a document optional"""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade():
    # NULL is now allowed. The data doesn't change
    op.alter_column("v3_documents", "author_id", existing_type=sa.Integer(), nullable=True)


def downgrade():
    # Fails if a document has no author: PostgreSQL protects the data
    op.alter_column("v3_documents", "author_id", existing_type=sa.Integer(), nullable=False)
