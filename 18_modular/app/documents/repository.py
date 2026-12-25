"""Only saves and reads data. To use PostgreSQL, you would change only this file."""

from .schemas import Document


class DocumentRepository:
    def __init__(self):
        self._documents: dict[int, Document] = {}

    def add(self, title: str) -> Document:
        document = Document(id=len(self._documents) + 1, title=title)
        self._documents[document.id] = document
        return document

    def get(self, doc_id: int) -> Document | None:
        return self._documents.get(doc_id)

    def get_all(self) -> list[Document]:
        return list(self._documents.values())
