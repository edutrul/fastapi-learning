from fastapi import FastAPI

app = FastAPI()


@app.get("/documents")
def get_documents(q: str | None = None):
    print(f"GET {q=}")
    return {"message": "Getting documents", "q": q}


@app.post("/documents")
def create_document(document: dict):
    print(f"POST {document=}")
    print(document['firstname'])
    print(document['additionalProp1']['age'])
    return {"message": "Creating document", "document": document}


@app.put("/documents/{doc_id}")
def update_document(doc_id: int, document: dict):
    print(f"PUT {doc_id=} {document=}")
    return {"message": "Updating document", "doc_id": doc_id}


@app.delete("/documents/{doc_id}")
def delete_document(doc_id: int):
    print(f"DELETE {doc_id=}")
    return {"message": "Deleting document", "doc_id": doc_id}

@app.get("/greet/{name}", summary="Greet something to someone", tags=["greetings"])
def greet(name: str, message: str = "Hello"):
    """
    Greets a person by name.

    If you don't send a **message**, it says `Hello`.
    """
    print(f"{name=} {message=}")
    return {"message": f"{message}, {name}"}