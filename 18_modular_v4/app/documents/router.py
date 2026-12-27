"""Only HTTP. No try/except: main.py turns the errors into 404 and 409."""

from typing import Annotated

from fastapi import APIRouter, Depends

from ..authors.router import AuthorServiceDep
from ..database import SessionDep
from .models import Document, DocumentCreate, DocumentPublic, DocumentUpdate
from .repository import DocumentRepository
from .service import DocumentService

router = APIRouter(prefix="/documents", tags=["documents"])


# FastAPI creates the session once per request, and both services share it
def get_document_service( session: SessionDep, author_service: AuthorServiceDep) -> DocumentService:
    return DocumentService(DocumentRepository(session), author_service)


DocumentServiceDep = Annotated[DocumentService, Depends(get_document_service)]


# We return the table object (Document), and response_model decides what goes out (level 06)
@router.post("", status_code=201, response_model=DocumentPublic)
def create_document(data: DocumentCreate, document_service: DocumentServiceDep) -> Document:
    return document_service.create(data)


@router.get("", response_model=list[DocumentPublic])
def get_documents(document_service: DocumentServiceDep) -> list[Document]:
    return document_service.get_all()


@router.get("/{doc_id}", response_model=DocumentPublic)
def get_document(doc_id: int, document_service: DocumentServiceDep) -> Document:
    return document_service.get_document(doc_id)


# PUT replaces the whole document
@router.put("/{doc_id}", response_model=DocumentPublic)
def replace_document(
    doc_id: int, data: DocumentCreate, document_service: DocumentServiceDep
) -> Document:
    return document_service.replace(doc_id, data)


# PATCH changes only the fields you send
@router.patch("/{doc_id}", response_model=DocumentPublic)
def update_document(
    doc_id: int, data: DocumentUpdate, document_service: DocumentServiceDep
) -> Document:
    return document_service.update(doc_id, data)


# 204 = done, and there is nothing to return
@router.delete("/{doc_id}", status_code=204)
def delete_document(doc_id: int, document_service: DocumentServiceDep) -> None:
    document_service.delete(doc_id)
