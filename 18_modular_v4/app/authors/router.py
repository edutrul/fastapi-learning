from typing import Annotated

from fastapi import APIRouter, Depends

from ..database import SessionDep
from .models import Author, AuthorCreate, AuthorPublic
from .repository import AuthorRepository
from .service import AuthorService

router = APIRouter(prefix="/authors", tags=["authors"])


def get_author_service(session: SessionDep) -> AuthorService:
    return AuthorService(AuthorRepository(session))


# The documents module uses this too
AuthorServiceDep = Annotated[AuthorService, Depends(get_author_service)]


# We return the table object (Author), and response_model decides what goes out (level 06)
@router.post("", status_code=201, response_model=AuthorPublic)
def create_author(data: AuthorCreate, author_service: AuthorServiceDep) -> Author:
    return author_service.create(data)


@router.get("", response_model=list[AuthorPublic])
def get_authors(author_service: AuthorServiceDep) -> list[Author]:
    return author_service.get_all()


@router.get("/{author_id}", response_model=AuthorPublic)
def get_author(author_id: int, author_service: AuthorServiceDep) -> Author:
    return author_service.get_author(author_id)
