from ..errors import NotFoundError
from .models import Author, AuthorCreate
from .repository import AuthorRepository


class AuthorService:
    def __init__(self, author_repository: AuthorRepository):
        self.author_repository = author_repository

    def create(self, data: AuthorCreate) -> Author:
        # From JSON to table. This is like doing: Author(name=data.name)
        return self.author_repository.save(Author.model_validate(data))

    def get_author(self, author_id: int) -> Author:
        author = self.author_repository.get_author(author_id)
        if author is None:
            raise NotFoundError("Author not found")
        return author

    def get_all(self) -> list[Author]:
        return self.author_repository.get_all()
