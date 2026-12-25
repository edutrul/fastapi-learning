"""Only HTTP: routes, status codes, and turning errors into responses."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from .repository import DocumentRepository
from .schemas import Document, DocumentCreate
from .service import DocumentService, DuplicateTitleError

# prefix and tags apply to every route in this file
router = APIRouter(prefix="/documents", tags=["documents"])

repository = DocumentRepository()  # one for the whole app, so the data is shared


def get_service() -> DocumentService:
    return DocumentService(repository)


Service = Annotated[DocumentService, Depends(get_service)]


@router.post("", status_code=201)
def create_document(document: DocumentCreate, service: Service) -> Document:
    try:
        return service.create(document.title)
    except DuplicateTitleError:
        raise HTTPException(status_code=409, detail="That title already exists")


@router.get("")
def get_documents(service: Service) -> list[Document]:
    return service.get_all()


@router.get("/{doc_id}")
def get_document(doc_id: int, service: Service) -> Document:
    document = service.get(doc_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return document
