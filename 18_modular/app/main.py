"""Level 18 - Modular architecture: split a big app into small files.

Run:  uv run uvicorn app.main:app --app-dir 18_modular --reload --port 8001

A request goes:  router (HTTP) -> service (rules) -> repository (data)
"""

from fastapi import FastAPI

from .documents.router import router as documents_router

app = FastAPI(title="Level 18 - Modular Architecture")

# Each feature has its own folder and router. main.py only connects them.
app.include_router(documents_router)
