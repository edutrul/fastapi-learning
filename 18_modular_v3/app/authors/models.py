"""The table in PostgreSQL. schemas.py is the JSON, models.py is the database."""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base


class AuthorTable(Base):
    __tablename__ = "v3_authors"

    # Integer + primary key = autoincrement, SQLAlchemy adds it by itself.
    # This is like writing: mapped_column(primary_key=True, autoincrement=True)
    # And in SQL: id SERIAL PRIMARY KEY
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
