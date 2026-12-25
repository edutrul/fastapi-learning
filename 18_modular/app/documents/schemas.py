"""The shape of the data that comes in and goes out."""

from pydantic import BaseModel, Field


class DocumentCreate(BaseModel):
    title: str = Field(min_length=3)


class Document(DocumentCreate):  # has title too
    id: int
