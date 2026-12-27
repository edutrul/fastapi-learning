"""The table in PostgreSQL. schemas.py is the JSON, models.py is the database."""

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..authors.models import AuthorTable
from ..database import Base


class DocumentTable(Base):
    __tablename__ = "v3_documents"

    # Autoincrement too, like in AuthorTable
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    content: Mapped[str] = mapped_column(Text)

    # A real column: saves only the number. PostgreSQL checks that the author exists.
    # "| None" means the author is optional (NULL)
    author_id: Mapped[int | None] = mapped_column(ForeignKey("v3_authors.id"))

    # Not a column: a shortcut to get the author object with document.author
    # lazy="joined" brings it in the same query, with a LEFT JOIN: a document
    # without author still appears, with author = None
    author: Mapped[AuthorTable | None] = relationship(lazy="joined")

    def __repr__(self) -> str:
        return f"DocumentTable(id={self.id}, title={self.title!r}, author_id={self.author_id})"
