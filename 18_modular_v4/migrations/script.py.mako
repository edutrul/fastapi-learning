"""${message}"""

import sqlalchemy as sa
import sqlmodel  # noqa: F401 (Alembic writes sqlmodel types here)
from alembic import op
${imports if imports else ""}

revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}


def upgrade():
    ${upgrades if upgrades else "pass"}


def downgrade():
    ${downgrades if downgrades else "pass"}
