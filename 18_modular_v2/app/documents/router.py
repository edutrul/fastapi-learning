"""Only HTTP. No try/except: main.py turns the errors into 404 and 409."""

from typing import Annotated

from fastapi import APIRouter, Depends

from ..authors.router import AuthorServiceDep
from .repository import DocumentRepository
from .schemas import Document, DocumentCreate, DocumentUpdate
from .service import DocumentService

router = APIRouter(prefix="/documents", tags=["documents"])

repository = DocumentRepository()


# A dependency that needs another one: FastAPI creates the authors service first
def get_document_service(authors: AuthorServiceDep) -> DocumentService:
    return DocumentService(repository, authors)


DocumentServiceDep = Annotated[DocumentService, Depends(get_document_service)]


@router.post("", status_code=201)
def create_document(data: DocumentCreate, service: DocumentServiceDep) -> Document:
    return service.create(data)


@router.get("")
def get_documents(service: DocumentServiceDep) -> list[Document]:
    return service.get_all()


@router.get("/{doc_id}")
def get_document(doc_id: int, service: DocumentServiceDep) -> Document:
    return service.get(doc_id)


# PUT replaces the whole document
@router.put("/{doc_id}")
def replace_document(
    doc_id: int, data: DocumentCreate, service: DocumentServiceDep
) -> Document:
    return service.replace(doc_id, data)


# PATCH changes only the fields you send
@router.patch("/{doc_id}")
def update_document(
    doc_id: int, data: DocumentUpdate, service: DocumentServiceDep
) -> Document:
    return service.update(doc_id, data)


# 204 = done, and there is nothing to return
@router.delete("/{doc_id}", status_code=204)
def delete_document(doc_id: int, service: DocumentServiceDep) -> None:
    service.delete(doc_id)
