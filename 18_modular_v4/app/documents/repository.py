"""The only file of this module that talks to the database."""

from sqlmodel import Session, func, select

from .models import Document


class DocumentRepository:
    def __init__(self, session: Session):
        self.session = session

    # For new and existing documents: the session knows if it needs INSERT or UPDATE
    def save(self, document: Document) -> Document:
        self.session.add(document)
        self.session.commit()
        self.session.refresh(document)  # read the row again, with its id and its author
        return document

    def get_document(self, doc_id: int) -> Document | None:
        # Brings the author too, if it has one (see lazy="joined" in models.py)
        return self.session.get(Document, doc_id)

    def get_all(self) -> list[Document]:
        return list(self.session.exec(select(Document).order_by(Document.id)))

    # A real app also needs a UNIQUE index: two requests could arrive at the same time
    def title_exists(self, title: str, except_id: int | None = None) -> bool:
        query = select(Document.id).where(func.lower(Document.title) == title.lower())
        if except_id is not None:
            query = query.where(Document.id != except_id)
        return self.session.exec(query).first() is not None

    def delete(self, document: Document) -> None:
        self.session.delete(document)
        self.session.commit()  # DELETE
