"""Alembic runs this file to know which database and which models to use."""

from alembic import context
from sqlmodel import SQLModel

# Importing the models adds their tables to SQLModel.metadata
import app.authors.models  # noqa: F401
import app.documents.models  # noqa: F401
from app.database import engine


# The database also has tables from other levels: ignore the ones that are not ours
def include_object(obj, name, type_, reflected, compare_to):
    return not (type_ == "table" and reflected and compare_to is None)


engine.echo = False  # don't print Alembic's own queries

with engine.connect() as connection:
    context.configure(
        connection=connection,
        target_metadata=SQLModel.metadata,
        include_object=include_object,
        version_table="v4_alembic_version",  # each level has its own
    )
    with context.begin_transaction():
        context.run_migrations()
