# FastAPI Learning

Small, complete FastAPI examples, one topic per file. Work in progress: levels 14 to 20 are coming.

## Run a level

You need [uv](https://docs.astral.sh/uv/). Then:

```bash
uv sync
uv run uvicorn 05_pydantic:app --reload --port 8001
```

Open http://127.0.0.1:8001/docs, or use the `.http` file of that level in PyCharm.
Each request says which status code to expect. PyCharm also shows a run button for each level.

The `00_*` files are plain Python: `uv run python 00_pydantic_basics.py`

Levels 12 and 13 need PostgreSQL: `docker compose up -d --wait`

## Levels

| Level | Topic | File |
|---|---|---|
| 00 | Pydantic without FastAPI | `00_pydantic_basics.py`, `00_pydantic_forbid.py` |
| 01 | FastAPI and ASGI basics | `01_hello_world.py`, `01_4_asgi.py` |
| 02 | Endpoints and HTTP methods | `02_http_methods.py`, `02_http_methods_v2.py` |
| 03 | Path parameters | `03_path_params.py` |
| 04 | Query parameters | `04_query_params.py` |
| 05 | Request body and Pydantic | `05_pydantic.py` |
| 06 | Response models | `06_response_models.py` |
| 07 | Validation and error handling | `07_errors.py` |
| 08 | Dependency injection | `08_depends.py` |
| 09 | Async/await and concurrency | `09_async.py` |
| 10 | Lifespan | `10_lifespan.py` |
| 11 | Middleware | `11_middleware.py` |
| 12 | PostgreSQL and connection pooling | `12_postgres.py` |
| 13 | Migrations with Alembic | [`13_alembic/`](13_alembic/README.md) |
