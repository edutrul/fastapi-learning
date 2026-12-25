"""Level 03 - Path parameters: values that are part of the URL path."""

from enum import Enum
from typing import Annotated

from fastapi import FastAPI, Path

app = FastAPI(title="Level 03 - Path Parameters")


class Category(str, Enum):
    legal = "legal"
    finance = "finance"


# Order matters: "/documents/latest" must go before "/documents/{doc_id}",
# otherwise FastAPI would try to use "latest" as the doc_id.
@app.get("/documents/latest")
def get_latest_document():
    return {"document": "the latest one"}


# ge=1 means "greater than or equal to 1"
@app.get("/documents/{doc_id}")
def get_document(doc_id: Annotated[int, Path(ge=1)]):
    print(f"{doc_id=} {type(doc_id)=}")
    return {"doc_id": doc_id}


# An Enum only accepts its own values. /docs shows them as a dropdown.
@app.get("/categories/{category}")
def get_category(category: Category):
    return {"category": category, "is_legal": category is Category.legal}


# ":path" lets the value contain slashes
@app.get("/files/{file_path:path}")
def get_file(file_path: str):
    return {"file_path": file_path}
