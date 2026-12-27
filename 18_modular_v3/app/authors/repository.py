"""The only file of this module that talks to the database."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import AuthorTable
from .schemas import Author, AuthorCreate


class AuthorRepository:
    def __init__(self, session: Session):
        self.session = session

    def add(self, data: AuthorCreate) -> Author:
        # model_dump() makes a dict, and ** passes each key as an argument.
        # AuthorTable(**{"name": "Ana"}) is like doing AuthorTable(name="Ana")
        row = AuthorTable(**data.model_dump())
        self.session.add(row)  # nothing is sent yet, row.id is still None
        self.session.commit()  # INSERT. PostgreSQL creates the id, now row.id is 1
        return Author.model_validate(row)

    def get_author(self, author_id: int) -> Author | None:
        row = self.session.get(AuthorTable, author_id)  # SELECT ... WHERE id = ...
        return Author.model_validate(row) if row else None

    def get_all(self) -> list[Author]:
        rows = self.session.scalars(select(AuthorTable).order_by(AuthorTable.id))
        return [Author.model_validate(row) for row in rows]
