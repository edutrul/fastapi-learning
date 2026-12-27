"""The table and the JSON in the same file. In v3 they were models.py and schemas.py."""

from sqlmodel import Field, Relationship, SQLModel

from ..authors.models import Author, AuthorPublic


# The fields that all the others share, written only once.
# foreign_key only matters in the table, the JSON models ignore it
class DocumentBase(SQLModel):
    title: str = Field(min_length=3, max_length=200)
    content: str = ""
    author_id: int | None = Field(default=None, foreign_key="v4_authors.id")


# The table. Careful: Document(title="") does NOT validate, because table models never do.
# Document.model_validate(...) does
class Document(DocumentBase, table=True):
    __tablename__ = "v4_documents"

    id: int | None = Field(default=None, primary_key=True)

    # Not a column: a shortcut to get the author object with document.author.
    # lazy="joined" brings it in the same query, with a LEFT JOIN
    author: Author | None = Relationship(sa_relationship_kwargs={"lazy": "joined"})


# POST and PUT: the whole document
class DocumentCreate(DocumentBase):
    pass


# PATCH: every field is optional, send only what you want to change.
# These defaults are never saved, because the service uses exclude_unset=True
class DocumentUpdate(SQLModel):
    title: str = Field(default="", min_length=3, max_length=200)
    content: str = ""
    author_id: int | None = None


# The JSON that goes out
class DocumentPublic(DocumentBase):
    id: int
    author: AuthorPublic | None = None  # the author, or null if it has none
