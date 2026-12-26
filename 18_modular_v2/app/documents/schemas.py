from pydantic import BaseModel, Field


# POST and PUT: the whole document
class DocumentCreate(BaseModel):
    title: str = Field(min_length=3)
    content: str = ""
    author_id: int


# PATCH: every field is optional, send only what you want to change.
# These defaults are never saved, because the service uses exclude_unset=True.
class DocumentUpdate(BaseModel):
    title: str = Field(default="", min_length=3)
    content: str = ""
    author_id: int = 0


class Document(DocumentCreate):  # has title, content and author_id too
    id: int
