"""Level 08 v2 - Why Depends is useful: the checks are written once, not in every endpoint.

The chain:  get_user (are you logged in?) -> get_my_document (does it exist? is it yours?) -> endpoint
"""

from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException

app = FastAPI(title="Level 08 v2 - Depends")

documents = {
    1: {"id": 1, "title": "Luis doc", "owner": "luis", "published": False},
    2: {"id": 2, "title": "Ana doc", "owner": "ana", "published": False},
}


# X-User is only a demo: anyone can write any name. Real login is in level 14.
def get_user(x_user: Annotated[str | None, Header()] = None) -> str:
    print(f"1. get_user: {x_user=}")
    if x_user is None:
        raise HTTPException(status_code=401, detail="Send the X-User header")
    return x_user


# doc_id comes from the path, user comes from get_user
def get_my_document(doc_id: int, user: Annotated[str, Depends(get_user)]) -> dict:
    print(f"2. get_my_document: {doc_id=} {user=}")
    if doc_id not in documents:
        raise HTTPException(status_code=404, detail="Document not found")
    if documents[doc_id]["owner"] != user:
        raise HTTPException(status_code=403, detail="This is not your document")
    return documents[doc_id]


# A short name, so we don't repeat the whole Annotated in each endpoint
MyDocument = Annotated[dict, Depends(get_my_document)]
print("Mydocument: ", MyDocument)


# If an endpoint runs, all the checks already passed. Each one only does its own job.
@app.get("/documents/{doc_id}")
def read_document(document: MyDocument):
    print("3. read_document")
    return document


@app.post("/documents/{doc_id}/publish")
def publish_document(document: MyDocument):
    print("3. publish_document")
    document["published"] = True
    return document


@app.delete("/documents/{doc_id}", status_code=204)
def delete_document(document: MyDocument):
    print("3. delete_document")
    del documents[document["id"]]
