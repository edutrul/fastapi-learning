"""The rules: if there is an author, it must exist, and titles can't repeat."""

from ..authors.service import AuthorService
from ..errors import ConflictError, NotFoundError
from .models import Document, DocumentCreate, DocumentUpdate
from .repository import DocumentRepository


class DocumentService:
    # It asks the authors service, never the authors repository:
    # each module is the only one that touches its own data
    def __init__(self, document_repository: DocumentRepository, author_service: AuthorService):
        self.document_repository = document_repository
        self.author_service = author_service

    def create(self, data: DocumentCreate) -> Document:
        self._check_rules(data.model_dump())
        # From JSON to table. This is like doing:
        # Document(title=data.title, content=data.content, author_id=data.author_id)
        return self.document_repository.save(Document.model_validate(data))

    def get_document(self, doc_id: int) -> Document:
        document = self.document_repository.get_document(doc_id)
        if document is None:
            raise NotFoundError("Document not found")
        return document

    def get_all(self) -> list[Document]:
        return self.document_repository.get_all()

    # PUT: every field, also the ones that were not sent (they get their default)
    def replace(self, doc_id: int, data: DocumentCreate) -> Document:
        return self._change(doc_id, data.model_dump())

    # PATCH: only the fields that were sent. This is the only difference with PUT!
    def update(self, doc_id: int, data: DocumentUpdate) -> Document:
        return self._change(doc_id, data.model_dump(exclude_unset=True))

    def delete(self, doc_id: int) -> None:
        self.document_repository.delete(self.get_document(doc_id))

    def _change(self, doc_id: int, changes: dict) -> Document:
        document = self.get_document(doc_id)
        self._check_rules(changes, doc_id)
        # With {"title": "New"}, this is like doing: document.title = "New"
        document.sqlmodel_update(changes)
        return self.document_repository.save(document)

    # Written once, used by POST, PUT and PATCH. A PATCH may not have every field, so .get()
    def _check_rules(self, fields: dict, doc_id: int | None = None) -> None:
        author_id = fields.get("author_id")
        if author_id is not None:
            self.author_service.get_author(author_id)  # raises NotFoundError if missing

        title = fields.get("title")
        # A document can keep its own title, so skip itself
        if title is not None and self.document_repository.title_exists(title, except_id=doc_id):
            raise ConflictError("That title already exists")
