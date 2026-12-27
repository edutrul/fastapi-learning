"""The only file of this module that talks to the database."""

from sqlmodel import Session, select

from .models import Author


class AuthorRepository:
    def __init__(self, session: Session):
        self.session = session

    def save(self, author: Author) -> Author:
        self.session.add(author)
        self.session.commit()  # INSERT. PostgreSQL creates the id
        self.session.refresh(author)  # read the row again, now with its id
        return author

    def get_author(self, author_id: int) -> Author | None:
        return self.session.get(Author, author_id)  # SELECT ... WHERE id = ...

    def get_all(self) -> list[Author]:
        return list(self.session.exec(select(Author).order_by(Author.id)))
