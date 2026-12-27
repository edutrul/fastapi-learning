"""Only saves and reads data. To use PostgreSQL, you would change only this file."""

from .schemas import Document, DocumentCreate


class DocumentRepository:
    def __init__(self):
        self._documents: dict[int, Document] = {}
        # Now we can delete, so len() + 1 could repeat an id. We count instead,
        # like PostgreSQL does: a deleted id is never used again.
        self._last_id = 0

    def add(self, data: DocumentCreate) -> Document:
        self._last_id += 1
        document = Document(id=self._last_id, **data.model_dump())
        return self.save(document)

    def save(self, document: Document) -> Document:
        self._documents[document.id] = document
        return document

    def get_document(self, doc_id: int) -> Document | None:
        return self._documents.get(doc_id)

    def get_all(self) -> list[Document]:
        return list(self._documents.values())

    def delete(self, doc_id: int) -> None:
        del self._documents[doc_id]
