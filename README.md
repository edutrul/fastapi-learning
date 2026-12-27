# FastAPI Learning

Small, complete FastAPI examples, one topic per file. No AI API key needed.

## Diagrams

- [Atlas](docs/README.md): the whole course in a few drawings
- [Details](docs/details.md): one drawing for each important idea
- [If you come from Java](docs/from-java.md): Spring Boot and Hibernate
- [If you come from Drupal](docs/from-drupal.md): routes, services, hooks and entities

## Run a level

You need [uv](https://docs.astral.sh/uv/). Then:

```bash
uv sync
uv run uvicorn 05_pydantic:app --reload --port 8001
```

Open http://127.0.0.1:8001/docs, or use the `.http` file of that level in PyCharm.
Each request says which status code to expect. PyCharm also shows a run button for each level.

The `00_*` files are plain Python: `uv run python 00_pydantic_basics.py`

Levels 12, 13, 18 v3, 18 v4 and 21 need PostgreSQL: `docker compose up -d --wait`

## Levels

| Level | Topic | File | Diagram |
|---|---|---|---|
| 00 | Python basics: `Annotated` and `yield` | [`00_annotated.py`](00_annotated.py), [`00_annotated_v2.py`](00_annotated_v2.py), [`00_yield.py`](00_yield.py) |  |
| 00 | Pydantic without FastAPI | [`00_pydantic_basics.py`](00_pydantic_basics.py), [`00_pydantic_forbid.py`](00_pydantic_forbid.py) |  |
| 01 | FastAPI and ASGI basics | [`01_hello_world.py`](01_hello_world.py), [`01_4_asgi.py`](01_4_asgi.py) | [see](docs/README.md#2-the-life-of-a-request) |
| 02 | Endpoints and HTTP methods | [`02_http_methods.py`](02_http_methods.py), [`02_http_methods_v2.py`](02_http_methods_v2.py) | [see](docs/README.md#2-the-life-of-a-request) |
| 03 | Path parameters | [`03_path_params.py`](03_path_params.py) | [see](docs/README.md#2-the-life-of-a-request) |
| 04 | Query parameters | [`04_query_params.py`](04_query_params.py) | [see](docs/README.md#2-the-life-of-a-request) |
| 05 | Request body and Pydantic | [`05_pydantic.py`](05_pydantic.py) | [see](docs/details.md#pydantic-the-trip-of-the-data) |
| 06 | Response models | [`06_response_models.py`](06_response_models.py) | [see](docs/details.md#pydantic-the-trip-of-the-data) |
| 07 | Validation and error handling | [`07_errors.py`](07_errors.py) | [see](docs/details.md#the-two-kinds-of-404) |
| 08 | Dependency injection | [`08_depends.py`](08_depends.py), [`08_depends_v2.py`](08_depends_v2.py) | [see](docs/details.md#depends-a-chain) |
| 09 | Async/await and concurrency | [`09_async.py`](09_async.py), [`09_async_v2.py`](09_async_v2.py) | [see](docs/details.md#async-what-blocks-the-server) |
| 10 | Lifespan | [`10_lifespan.py`](10_lifespan.py) | [see](docs/README.md#3-what-lives-for-how-long) |
| 11 | Middleware | [`11_middleware.py`](11_middleware.py) | [see](docs/README.md#3-what-lives-for-how-long) |
| 12 | PostgreSQL and connection pooling | [`12_postgres.py`](12_postgres.py) | [see](docs/details.md#the-connection-pool) |
| 13 | Migrations with Alembic | [`13_alembic/`](13_alembic/README.md) | [see](docs/details.md#alembic-a-staircase) |
| 14 | Authentication and authorization | [`14_auth.py`](14_auth.py) | [see](docs/details.md#auth-login-once-then-show-the-token) |
| 15 | Background tasks | [`15_background_tasks.py`](15_background_tasks.py) | [see](docs/details.md#background-tasks) |
| 16 | Streaming and Server-Sent Events | [`16_streaming_sse.py`](16_streaming_sse.py) | [see](docs/details.md#server-sent-events) |
| 17 | Testing with pytest and HTTPX | [`17_testing.py`](17_testing.py) | [see](docs/details.md#testing-without-a-server) |
| 18 | Modular architecture | [`18_modular/`](18_modular/), [`18_modular_v2/`](18_modular_v2/), [`18_modular_v3/`](18_modular_v3/) (PostgreSQL + SQLAlchemy), [`18_modular_v4/`](18_modular_v4/) (SQLModel) | [see](docs/details.md#modular-from-v1-to-v4) |
| 19 | LangGraph | [`19_langgraph.py`](19_langgraph.py) | [see](docs/details.md#langgraph) |
| 20 | Agentic RAG API | [`20_agentic_rag.py`](20_agentic_rag.py) | [see](docs/details.md#agentic-rag) |
| 21 | SQLAlchemy session, next to Drupal (PostgreSQL) | [`21_session.py`](21_session.py) |  |

Two levels run differently:

```bash
uv run pytest 17_testing.py -v
uv run uvicorn app.main:app --app-dir 18_modular --reload --port 8001
```

Users, passwords and keys in these files are demo values for your own computer only.
