from ..errors import NotFoundError
from .repository import AuthorRepository
from .schemas import Author, AuthorCreate


class AuthorService:
    def __init__(self, author_repository: AuthorRepository):
        self.author_repository = author_repository

    def create(self, data: AuthorCreate) -> Author:
        return self.author_repository.add(data)

    def get_author(self, author_id: int) -> Author:
        author = self.author_repository.get_author(author_id)
        if author is None:
            raise NotFoundError("Author not found")
        return author

    def get_all(self) -> list[Author]:
        return self.author_repository.get_all()
