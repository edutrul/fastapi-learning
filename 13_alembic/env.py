"""Alembic runs this file to know which database and which models to use."""

import os

from alembic import context
from sqlalchemy import create_engine

from models import Base

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://learning:learning@127.0.0.1:5433/learning")


# Level 12 created "documents" by hand, so Alembic should ignore tables that are not in models.py
def include_object(obj, name, type_, reflected, compare_to):
    return not (type_ == "table" and reflected and compare_to is None)


# "+psycopg" tells SQLAlchemy which PostgreSQL library to use
engine = create_engine(DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1))

with engine.connect() as connection:
    context.configure(
        connection=connection, target_metadata=Base.metadata, include_object=include_object
    )
    with context.begin_transaction():
        context.run_migrations()
