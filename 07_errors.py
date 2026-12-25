"""Level 07 - Validation and error handling."""

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, field_validator

app = FastAPI(title="Level 07 - Validation and Errors")

documents: dict[int, dict] = {1: {"id": 1, "title": "First doc", "locked": True}}


class DocumentCreate(BaseModel):
    title: str

    # Your own rule. Raising ValueError here becomes a 422.
    @field_validator("title")
    @classmethod
    def title_not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("title cannot be blank")
        return value


# Your own exception, with one place that decides how it looks in HTTP
class DocumentLockedError(Exception):
    def __init__(self, doc_id: int):
        self.doc_id = doc_id


@app.exception_handler(DocumentLockedError)
def handle_locked(request: Request, error: DocumentLockedError):
    return JSONResponse(status_code=423, content={"detail": f"Document {error.doc_id} is locked"})


@app.get("/documents/{doc_id}")
def get_document(doc_id: int):
    if doc_id not in documents:
        raise HTTPException(status_code=404, detail="Document not found")
    return documents[doc_id]


@app.post("/documents", status_code=201)
def create_document(document: DocumentCreate):
    if any(d["title"] == document.title for d in documents.values()):
        raise HTTPException(status_code=409, detail="That title already exists")
    doc_id = max(documents, default=0) + 1
    documents[doc_id] = {"id": doc_id, "title": document.title, "locked": False}
    return documents[doc_id]


@app.delete("/documents/{doc_id}", status_code=204)
def delete_document(doc_id: int):
    document = get_document(doc_id)  # reuses the 404 check
    if document["locked"]:
        raise DocumentLockedError(doc_id)
    del documents[doc_id]
