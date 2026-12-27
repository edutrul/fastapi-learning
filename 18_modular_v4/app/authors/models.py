"""The table and the JSON in the same file. In v3 they were models.py and schemas.py."""

from sqlmodel import Field, SQLModel


# The fields that all the others share, written only once
class AuthorBase(SQLModel):
    name: str = Field(min_length=2, max_length=100)


# table=True makes it a table in PostgreSQL. Without it, it is only a Pydantic model
class Author(AuthorBase, table=True):
    __tablename__ = "v4_authors"

    # Autoincrement. It is None until PostgreSQL creates the id
    id: int | None = Field(default=None, primary_key=True)


# The JSON that comes in: no id
class AuthorCreate(AuthorBase):
    pass


# The JSON that goes out: always with id
class AuthorPublic(AuthorBase):
    id: int
