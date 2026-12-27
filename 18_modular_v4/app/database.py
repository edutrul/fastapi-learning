"""The connection to PostgreSQL. Every repository uses the session from here."""

import os
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, create_engine

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://learning:learning@127.0.0.1:5433/learning")

# It is the same engine as in v3: SQLModel uses SQLAlchemy inside.
# echo=True prints the SQL that it writes for us
engine = create_engine(
    DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1), echo=True
)


# One session per request: open it, lend it, always close it
def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
