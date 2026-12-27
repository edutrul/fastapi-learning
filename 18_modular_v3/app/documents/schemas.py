from pydantic import BaseModel, ConfigDict, Field

from ..authors.schemas import Author


# POST and PUT: the whole document
class DocumentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    content: str = ""
    author_id: int | None = None  # optional


# PATCH: every field is optional, send only what you want to change.
# These defaults are never saved, because the service uses exclude_unset=True.
class DocumentUpdate(BaseModel):
    title: str = Field(default="", min_length=3, max_length=200)
    content: str = ""
    author_id: int | None = None


class Document(DocumentCreate):  # has title, content and author_id too
    # Lets Pydantic read a table object (row.title), not only a dict (row["title"])
    model_config = ConfigDict(from_attributes=True)

    id: int
    author: Author | None = None  # the author, or null if it has none
