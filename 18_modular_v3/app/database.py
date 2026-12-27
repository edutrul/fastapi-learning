"""The connection to PostgreSQL. Every repository uses the session from here."""

import os
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://learning:learning@127.0.0.1:5433/learning")

# The engine has the pool of connections (level 12). One for the whole app.
# echo=True prints the SQL that SQLAlchemy writes for us. Great for learning!
engine = create_engine(
    DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1), echo=True
)


# Every table class extends this one. Alembic uses it to know which tables exist.
class Base(DeclarativeBase):
    pass


# One session per request: open it, lend it, always close it.
# Both repositories of a request get the same session.
def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
