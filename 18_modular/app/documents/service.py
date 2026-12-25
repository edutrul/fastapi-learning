"""The rules of your app. It knows nothing about HTTP, so it is easy to test and reuse."""

from .repository import DocumentRepository
from .schemas import Document


class DuplicateTitleError(Exception):
    pass


class DocumentService:
    def __init__(self, repository: DocumentRepository):
        self.repository = repository

    def create(self, title: str) -> Document:
        if any(d.title.lower() == title.lower() for d in self.repository.get_all()):
            raise DuplicateTitleError
        return self.repository.add(title)

    def get(self, doc_id: int) -> Document | None:
        return self.repository.get(doc_id)

    def get_all(self) -> list[Document]:
        return self.repository.get_all()
