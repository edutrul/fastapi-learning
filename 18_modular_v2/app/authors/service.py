from ..errors import NotFoundError
from .repository import AuthorRepository
from .schemas import Author, AuthorCreate


class AuthorService:
    def __init__(self, repository: AuthorRepository):
        self.repository = repository

    def create(self, data: AuthorCreate) -> Author:
        return self.repository.add(data)

    def get(self, author_id: int) -> Author:
        author = self.repository.get(author_id)
        if author is None:
            raise NotFoundError("Author not found")
        return author

    def get_all(self) -> list[Author]:
        return self.repository.get_all()
