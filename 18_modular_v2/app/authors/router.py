from typing import Annotated

from fastapi import APIRouter, Depends

from .repository import AuthorRepository
from .schemas import Author, AuthorCreate
from .service import AuthorService

router = APIRouter(prefix="/authors", tags=["authors"])

author_repository = AuthorRepository()


def get_author_service() -> AuthorService:
    return AuthorService(author_repository)


# The documents module uses this too
AuthorServiceDep = Annotated[AuthorService, Depends(get_author_service)]


@router.post("", status_code=201)
def create_author(data: AuthorCreate, author_service: AuthorServiceDep) -> Author:
    return author_service.create(data)


@router.get("")
def get_authors(author_service: AuthorServiceDep) -> list[Author]:
    return author_service.get_all()


@router.get("/{author_id}")
def get_author(author_id: int, author_service: AuthorServiceDep) -> Author:
    return author_service.get_author(author_id)
