"""Level 18 v3 - The same app as v2, but the data lives in PostgreSQL.

1. docker compose up -d --wait
2. uv run alembic -c 18_modular_v3/alembic.ini upgrade head
3. uv run uvicorn app.main:app --app-dir 18_modular_v3 --reload --port 8001

New compared to v2:
- database.py: the connection, and one session per request
- models.py in each module: the tables, written as Python classes
- repository.py uses SQLAlchemy (an ORM), so we never write SQL
- each document includes its author, or null if it has none
To start again from zero, run step 2 with `downgrade base` and then `upgrade head`.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .authors.router import router as authors_router
from .documents.router import router as documents_router
from .errors import ConflictError, NotFoundError

app = FastAPI(title="Level 18 v3 - Modular + PostgreSQL")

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
