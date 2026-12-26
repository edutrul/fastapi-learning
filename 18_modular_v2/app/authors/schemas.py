from pydantic import BaseModel, Field


class AuthorCreate(BaseModel):
    name: str = Field(min_length=2)


class Author(AuthorCreate):  # has name too
    id: int
