"""The rules: the author must exist, and titles can't repeat."""

from ..authors.service import AuthorService
from ..errors import ConflictError, NotFoundError
from .repository import DocumentRepository
from .schemas import Document, DocumentCreate, DocumentUpdate


class DocumentService:
    # It asks the authors service, never the authors repository:
    # each module is the only one that touches its own data
    def __init__(self, document_repository: DocumentRepository, author_service: AuthorService):
        self.document_repository = document_repository
        self.author_service = author_service

    def create(self, data: DocumentCreate) -> Document:
        self._check_rules(data)
        return self.document_repository.add(data)

    def get_document(self, doc_id: int) -> Document:
        document = self.document_repository.get_document(doc_id)
        if document is None:
            raise NotFoundError("Document not found")
        return document

    def get_all(self) -> list[Document]:
        return self.document_repository.get_all()

    # PUT: the new data takes the place of everything, except the id
    def replace(self, doc_id: int, data: DocumentCreate) -> Document:
        self.get_document(doc_id)  # raises NotFoundError if it doesn't exist
        self._check_rules(data, doc_id)
        return self.document_repository.save(Document(id=doc_id, **data.model_dump()))

    # PATCH: keep the old data and change only the fields that were sent
    def update(self, doc_id: int, data: DocumentUpdate) -> Document:
        document = self.get_document(doc_id)
        updated = document.model_copy(update=data.model_dump(exclude_unset=True))
        self._check_rules(updated, doc_id)
        return self.document_repository.save(updated)

    def delete(self, doc_id: int) -> None:
        self.get_document(doc_id)
        self.document_repository.delete(doc_id)

    # Written once, used by POST, PUT and PATCH
    def _check_rules(self, data: DocumentCreate, doc_id: int | None = None) -> None:
        print("data..:", data)
        print("self.author_service.get_all", self.author_service.get_all())
        self.author_service.get_author(data.author_id)  # raises NotFoundError if it doesn't exist
        for other in self.document_repository.get_all():
            # A document can keep its own title, so skip itself
            if other.id != doc_id and other.title.lower() == data.title.lower():
                raise ConflictError("That title already exists")
