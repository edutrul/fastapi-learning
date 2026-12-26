from typing import Annotated

from fastapi import APIRouter, Depends

from .repository import AuthorRepository
from .schemas import Author, AuthorCreate
from .service import AuthorService

router = APIRouter(prefix="/authors", tags=["authors"])

repository = AuthorRepository()


def get_author_service() -> AuthorService:
    return AuthorService(repository)


# The documents module uses this too
AuthorServiceDep = Annotated[AuthorService, Depends(get_author_service)]


@router.post("", status_code=201)
def create_author(data: AuthorCreate, service: AuthorServiceDep) -> Author:
    return service.create(data)


@router.get("")
def get_authors(service: AuthorServiceDep) -> list[Author]:
    return service.get_all()


@router.get("/{author_id}")
def get_author(author_id: int, service: AuthorServiceDep) -> Author:
    return service.get(author_id)
