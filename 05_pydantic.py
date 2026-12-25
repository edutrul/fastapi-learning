from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Level 05 - Pydantic")

# Our "database" for now: it is emptied every time the server restarts.
documents: list[dict] = []


class Author(BaseModel):
    name: str
    email: str


class DocumentCreate(BaseModel):
    title: str = Field(min_length=3)
    content: str
    published: bool = False  # optional, because it has a default
    author: Author  # a model inside another model


# For PATCH: every field has a default, so you can send only the ones you want to change.
# These defaults are never saved, because exclude_unset (below) leaves them out.
class DocumentUpdate(BaseModel):
    title: str = Field(default="", min_length=3)
    content: str = ""
    published: bool = False


@app.post("/documents", tags=["documents"])
def create_document(document: DocumentCreate):
    """Create a document."""
    print(f"{document.title=} {document.author.name=}")

    # model_dump() turns the model into a dict
    new_document = {"id": len(documents) + 1, **document.model_dump()}
    documents.append(new_document)
    return new_document


@app.get("/documents", tags=["documents"])
def get_documents():
    """List all the documents."""
    return documents


# doc_id comes from the path, notify from the query, document from the body
@app.put("/documents/{doc_id}", tags=["documents"])
def update_document(doc_id: int, document: DocumentCreate, notify: bool = False):
    """Show path, query and body together (it doesn't save anything yet)."""
    print(f"{doc_id=} {notify=} {document.title=}")
    return {"doc_id": doc_id, "notify": notify, "document": document}


# PUT sends the whole document. PATCH sends only what changed.
@app.patch("/documents/{doc_id}", tags=["documents"])
def patch_document(doc_id: int, changes: DocumentUpdate):
    """Update only the fields you send."""
    new_values = changes.model_dump(exclude_unset=True)  # only what the client sent
    print(f"{changes.model_dump()=}")
    print(f"{new_values=}")

    for document in documents:
        if document["id"] == doc_id:
            document.update(new_values)
            return document
    raise HTTPException(status_code=404, detail="Document not found")
