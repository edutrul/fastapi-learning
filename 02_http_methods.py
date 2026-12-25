from fastapi import FastAPI

app = FastAPI()


@app.get("/documents")
def get_documents():
    return {"message": "Getting documents"}


@app.post("/documents")
def create_document():
    return {"message": "Creating document"}


@app.put("/documents")
def update_document():
    return {"message": "Updating documents"}


@app.delete("/documents")
def delete_documents():
    return {"message": "Deleting documents"}