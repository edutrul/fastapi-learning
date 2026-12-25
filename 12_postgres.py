"""Level 12 - PostgreSQL and connection pooling. Data survives a restart now!

First start the database:  docker compose up -d --wait

Opening a connection is slow, so a pool keeps some open and lends them to each request.
"""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool
from pydantic import BaseModel

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://learning:learning@127.0.0.1:5433/learning")

pool = AsyncConnectionPool(
    DATABASE_URL,
    min_size=1,  # always open
    max_size=5,  # never more than this
    open=False,  # lifespan opens it
    kwargs={"row_factory": dict_row},  # rows come as dicts
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await pool.open(wait=True, timeout=10)
    async with pool.connection() as conn:
        await conn.execute(
            "CREATE TABLE IF NOT EXISTS documents (id SERIAL PRIMARY KEY, title TEXT NOT NULL)"
        )
    yield
    await pool.close()


app = FastAPI(title="Level 12 - PostgreSQL", lifespan=lifespan)


class DocumentCreate(BaseModel):
    title: str


# `async with` borrows a connection. At the end it saves (commit) and gives it back.
# If there is an error, it undoes the changes (rollback).
@app.post("/documents", status_code=201)
async def create_document(document: DocumentCreate):
    async with pool.connection() as conn:
        # Always use %s for values. Never build SQL with f-strings: that allows SQL injection.
        cursor = await conn.execute(
            "INSERT INTO documents (title) VALUES (%s) RETURNING id, title", (document.title,)
        )
        return await cursor.fetchone()


@app.get("/documents")
async def get_documents():
    async with pool.connection() as conn:
        cursor = await conn.execute("SELECT id, title FROM documents ORDER BY id")
        return await cursor.fetchall()


@app.get("/documents/{doc_id}")
async def get_document(doc_id: int):
    async with pool.connection() as conn:
        cursor = await conn.execute("SELECT id, title FROM documents WHERE id = %s", (doc_id,))
        document = await cursor.fetchone()
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@app.get("/pool")
async def get_pool_stats():
    """How many connections exist and how many are free."""
    stats = pool.get_stats()
    return {"open": stats["pool_size"], "free": stats["pool_available"], "max": stats["pool_max"]}
