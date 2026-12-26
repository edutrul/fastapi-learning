"""Level 18 v2 - Two modules working together, with PUT, PATCH and DELETE.

Run:  uv run uvicorn app.main:app --app-dir 18_modular_v2 --reload --port 8001

New compared to v1:
- PUT, PATCH and DELETE
- a second module: authors. Each document belongs to an author
- errors become HTTP responses here, so the routers don't need try/except
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .authors.router import router as authors_router
from .documents.router import router as documents_router
from .errors import ConflictError, NotFoundError

app = FastAPI(title="Level 18 v2 - Modular Architecture")

# A new feature = a new folder and one more line here
app.include_router(authors_router)
app.include_router(documents_router)


# When any service raises NotFoundError, FastAPI runs this function.
# It does not run for every 404. There are two kinds:
#   /documents/999 -> the route exists, the document doesn't -> this function answers
#   /banana        -> no route has that path -> FastAPI answers {"detail": "Not Found"}
@app.exception_handler(NotFoundError)
def handle_not_found(request: Request, error: NotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(error)})


@app.exception_handler(ConflictError)
def handle_conflict(request: Request, error: ConflictError):
    return JSONResponse(status_code=409, content={"detail": str(error)})
