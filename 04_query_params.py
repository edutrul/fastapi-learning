"""Level 04 - Query parameters: options that go after the ? in the URL."""

from typing import Annotated

from fastapi import FastAPI, Query

app = FastAPI(title="Level 04 - Query Parameters")

documents = [
    {"id": 1, "title": "FastAPI guide", "tags": ["python", "api"], "published": True},
    {"id": 2, "title": "Pydantic guide", "tags": ["python"], "published": True},
    {"id": 3, "title": "Docker notes", "tags": ["devops"], "published": False},
    {"id": 4, "title": "SQL notes", "tags": ["database"], "published": True},
]


# skip and limit = pagination. They are optional because they have defaults.
@app.get("/documents")
def get_documents(
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 2,
):
    return {"total": len(documents), "items": documents[skip : skip + limit]}


# - q has no default, so it is required
# - published can be true, false, or not sent (None)
# - tag can be repeated: ?tag=python&tag=api
@app.get("/search")
def search(
    q: Annotated[str, Query(min_length=2)],
    published: bool | None = None,
    tag: Annotated[list[str] | None, Query()] = None,
):
    print(f"{q=} {published=} {tag=}")
    results = [d for d in documents if q.lower() in d["title"].lower()]
    if published is not None:
        results = [d for d in results if d["published"] == published]
    if tag:
        results = [d for d in results if set(tag) <= set(d["tags"])]  # has all the tags
    return results
