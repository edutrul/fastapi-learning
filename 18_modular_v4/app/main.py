"""Level 18 v4 - The same app as v3, but with SQLModel.

1. docker compose up -d --wait
2. uv run alembic -c 18_modular_v4/alembic.ini upgrade head
3. uv run uvicorn app.main:app --app-dir 18_modular_v4 --reload --port 8001

SQLModel = SQLAlchemy (tables) + Pydantic (JSON). New compared to v3:
- schemas.py is gone: models.py has the table and the JSON together
- the repository returns table objects, so there is no model_validate on the way out
- the URLs and the JSON are the same as in v3
To start again from zero, run step 2 with `downgrade base` and then `upgrade head`.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .authors.router import router as authors_router
from .documents.router import router as documents_router
from .errors import ConflictError, NotFoundError

app = FastAPI(title="Level 18 v4 - Modular + SQLModel")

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
