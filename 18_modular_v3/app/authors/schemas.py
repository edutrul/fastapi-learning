from pydantic import BaseModel, ConfigDict, Field


class AuthorCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)


class Author(AuthorCreate):  # has name too
    # Lets Pydantic read a table object (row.name), not only a dict (row["name"])
    model_config = ConfigDict(from_attributes=True)

    id: int
