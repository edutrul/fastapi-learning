from .schemas import Author, AuthorCreate


class AuthorRepository:
    def __init__(self):
        self._authors: dict[int, Author] = {}

    def add(self, data: AuthorCreate) -> Author:
        author = Author(id=len(self._authors) + 1, **data.model_dump())
        self._authors[author.id] = author
        return author

    def get_author(self, author_id: int) -> Author | None:
        return self._authors.get(author_id)

    def get_all(self) -> list[Author]:
        return list(self._authors.values())
