"""The only file of this module that talks to the database."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .models import DocumentTable
from .schemas import Document, DocumentCreate


class DocumentRepository:
    def __init__(self, session: Session):
        self.session = session

    def add(self, data: DocumentCreate) -> Document:
        # This is like doing:
        # DocumentTable(title=data.title, content=data.content, author_id=data.author_id)
        row = DocumentTable(**data.model_dump())
        self.session.add(row)
        self.session.commit()  # INSERT. PostgreSQL creates the id
        return Document.model_validate(row)

    def save(self, document: Document) -> Document:
        # merge finds the row with the same id and copies the new values
        # The author is not a column: saving author_id is enough
        row = self.session.merge(DocumentTable(**document.model_dump(exclude={"author"})))
        self.session.commit()  # UPDATE, only the columns that changed
        return Document.model_validate(row)

    def get_document(self, doc_id: int) -> Document | None:
        # Brings the author too, if it has one (see lazy="joined" in models.py)
        row = self.session.get(DocumentTable, doc_id)
        print("get_document row: ", row)
        print("get_document row: ", row.__repr__())
        return Document.model_validate(row) if row else None

    def get_all(self) -> list[Document]:
        rows = self.session.scalars(select(DocumentTable).order_by(DocumentTable.id))
        return [Document.model_validate(row) for row in rows]

    # v2 checked every document in Python. Now PostgreSQL does the search.
    # A real app also needs a UNIQUE index: two requests could arrive at the same time.
    def title_exists(self, title: str, except_id: int | None = None) -> bool:
        query = select(DocumentTable.id).where(func.lower(DocumentTable.title) == title.lower())
        if except_id is not None:
            query = query.where(DocumentTable.id != except_id)
        return self.session.scalars(query).first() is not None

    def delete(self, doc_id: int) -> None:
        row = self.session.get(DocumentTable, doc_id)
        if row is not None:
            self.session.delete(row)
            self.session.commit()  # DELETE
