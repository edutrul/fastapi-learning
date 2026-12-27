[← Back to the course](../README.md) · [Atlas](README.md)

# Details

One drawing for each important idea. The big picture is in the [Atlas](README.md).

- [Pydantic: the trip of the data](#pydantic-the-trip-of-the-data) (05, 06)
- [The two kinds of 404](#the-two-kinds-of-404) (07, 18 v2)
- [Depends: a chain](#depends-a-chain) (08)
- [Async: what blocks the server](#async-what-blocks-the-server) (09)
- [The connection pool](#the-connection-pool) (12)
- [Alembic: a staircase](#alembic-a-staircase) (13)
- [Auth: login once, then show the token](#auth-login-once-then-show-the-token) (14)
- [Background tasks](#background-tasks) (15)
- [Server-Sent Events](#server-sent-events) (16)
- [Testing without a server](#testing-without-a-server) (17)
- [Modular: from v1 to v4](#modular-from-v1-to-v4) (18)
- [LangGraph](#langgraph) (19)
- [Agentic RAG](#agentic-rag) (20)

## Pydantic: the trip of the data

File: [`05_pydantic.py`](../05_pydantic.py), [`06_response_models.py`](../06_response_models.py)

```mermaid
flowchart LR
    json1["JSON in"] -->|validates| create["DocumentCreate"]
    create -->|"model_dump()"| dict["dict"]
    dict --> save[("Saved data")]
    save -->|response model filters| public["Public model"]
    public --> json2["JSON out"]
    json1 -->|wrong data| error["422, and loc says where"]
```

`loc` tells you where the problem is: `["body", "title"]`, `["query", "token"]`, `["path", "doc_id"]`.

**PUT or PATCH?** The only difference is what happens with the fields you don't send:

```mermaid
flowchart TD
    q{"A field was not sent"} -->|PUT| put["It goes back to its default, or 422 if it is required"]
    q -->|PATCH| patch["It keeps its old value: exclude_unset=True"]
```

## The two kinds of 404

File: [`18_modular_v2/app/main.py`](../18_modular_v2/app/main.py)

```mermaid
flowchart TD
    banana["GET /banana"] --> r1{"Is there a route?"}
    r1 -->|no| f["FastAPI answers: Not Found"]
    doc["GET /documents/999"] --> r2{"Is there a route?"}
    r2 -->|yes| s["The service looks for document 999"]
    s -->|"raise NotFoundError"| h["Our handler answers: Document not found"]
```

## Depends: a chain

File: [`08_depends.py`](../08_depends.py), [`14_auth.py`](../14_auth.py)

You ask for the last piece, and FastAPI builds the rest from the bottom up.

```mermaid
flowchart TD
    endpoint["get_admin"] -->|needs| admin["require_admin"]
    admin -->|needs| user["get_current_user"]
    user -->|needs| scheme["oauth2_scheme: reads the header"]
    admin -.->|not an admin| e3["403 Admins only"]
    user -.->|fake or expired| e2["401 Invalid token"]
    scheme -.->|no token| e1["401 Not authenticated"]
```

If one link fails, the endpoint never runs.

## Async: what blocks the server

File: [`09_async.py`](../09_async.py), [`09_async_v2.py`](../09_async_v2.py)

```mermaid
flowchart TD
    start{"What does your code do?"} -->|"Waits, and the library has await"| a["async def + await"]
    start -->|"Waits, but there is no await version"| b["def: FastAPI uses a thread"]
    start -->|Heavy calculation| c["asyncio.to_thread, another process, or a queue"]
    start -->|Quick and simple| d["Either one works"]
    bad["async def + time.sleep or a slow call without await"] --> stop["Blocks everyone"]
```

A thread helps with heavy Python calculations only in part, because the threads share the GIL.
For big jobs, use another process.

## The connection pool

File: [`12_postgres.py`](../12_postgres.py)

```mermaid
sequenceDiagram
    participant R as Request
    participant P as Pool (max 5)
    participant DB as PostgreSQL
    Note over P,DB: lifespan opens the pool once
    R->>P: lend me a connection
    P-->>R: here is one, already open
    R->>DB: INSERT ... VALUES (%s)
    DB-->>R: the new row
    R->>P: commit, and I give it back
    Note over R,DB: with an error: rollback, and I give it back too
```

## Alembic: a staircase

File: [`13_alembic/`](../13_alembic/README.md)

```mermaid
stateDiagram-v2
    direction LR
    base: base (no table)
    v1: 0001 (id, title)
    v2: 0002 = head (id, title, published)
    base --> v1: upgrade 0001
    v1 --> v2: upgrade head
    v2 --> v1: downgrade 0001
    v1 --> base: downgrade base
```

- `upgrade` only goes up and `downgrade` only goes down. `current` tells you where you are.
- **Careful:** `downgrade` can delete data. Going from 0002 to 0001 deletes `published` and
  everything in it.

## Auth: login once, then show the token

File: [`14_auth.py`](../14_auth.py)

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API
    C->>A: POST /token (username, password)
    A->>A: compares with the saved hash
    A-->>C: a signed token (30 minutes)
    C->>A: GET /me, Authorization: Bearer token
    A->>A: checks the signature and the date
    A-->>C: 200, you are luis
    C->>A: GET /admin, same token
    A-->>C: 403, luis is not an admin
```

`tokenUrl="token"` is only for the **Authorize** button in `/docs`. The API never calls it.

## Background tasks

File: [`15_background_tasks.py`](../15_background_tasks.py)

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API
    participant T as Background task
    C->>A: POST /reports
    A-->>C: 202, id 1, processing
    A->>T: build_report(1)
    C->>A: GET /reports/1
    A-->>C: processing
    T->>T: works 3 seconds
    C->>A: GET /reports/1
    A-->>C: done
```

If the server stops, the pending tasks are lost. For important jobs, use a queue: Celery, ARQ or Dramatiq.

## Server-Sent Events

File: [`16_streaming_sse.py`](../16_streaming_sse.py)

One request, many pieces. The name of the event must be the same on both sides.

```mermaid
sequenceDiagram
    participant B as Browser
    participant A as API
    B->>A: GET /events (the connection stays open)
    loop each word
        A-->>B: event: word, data: the text
        B->>B: the "word" listener adds it to the page
    end
    A-->>B: event: done
    B->>B: close(), or it would connect again
```

## Testing without a server

File: [`17_testing.py`](../17_testing.py)

```mermaid
flowchart LR
    fixture["fixture: prepares the client"] --> test["test function"]
    param["parametrize: one run per row"] --> test
    test -->|TestClient| app["app, no network"]
    override["dependency_overrides: fake user"] -.->|replaces get_user| app
    app --> check{"assert"}
    check -->|equal| pass["PASSED"]
    check -->|different| fail["FAILED: expected and actual"]
```

## Modular: from v1 to v4

```mermaid
flowchart LR
    v1["v1: router, service, repository"] --> v2["v2: two modules, PUT, PATCH, DELETE"]
    v2 --> v3["v3: PostgreSQL, SQLAlchemy, Alembic"]
    v3 --> v4["v4: the same with SQLModel"]
```

**How FastAPI builds the services in v3.** Both services share one session per request:

```mermaid
flowchart BT
    session["get_session: one per request"] --> ar["AuthorRepository"]
    session --> dr["DocumentRepository"]
    ar --> as["AuthorService"]
    as -->|"injected into"| ds["DocumentService"]
    dr --> ds
    ds --> endpoint["create_document"]
```

DI brings the **tool** (`author_service`). The JSON brings the **number** (`author_id`).
Your code joins them: `self.author_service.get_author(data.author_id)`.

**Creating a document:**

```mermaid
sequenceDiagram
    participant C as Client
    participant R as router
    participant DS as DocumentService
    participant AS as AuthorService
    participant DB as PostgreSQL
    C->>R: POST /documents, author_id 1
    R->>DS: create(data)
    DS->>AS: get_author(1)
    AS->>DB: SELECT the author
    alt the author does not exist
        AS-->>C: NotFoundError, 404
    else it exists
        DS->>DB: is the title taken?
        DS->>DB: INSERT the document
        DB-->>C: 201, with its id and its author
    end
```

**The tables.** A document can have no author:

```mermaid
erDiagram
    v3_authors |o--o{ v3_documents : writes
    v3_authors {
        int id PK
        varchar name
    }
    v3_documents {
        int id PK
        varchar title
        text content
        int author_id FK "can be NULL"
    }
```

**v3 or v4?**

```mermaid
flowchart TD
    subgraph three["v3: SQLAlchemy"]
        m3["models.py: the table"]
        s3["schemas.py: the JSON"]
    end
    subgraph four["v4: SQLModel"]
        base["DocumentBase: the shared fields"] --> t["Document, table=True"]
        base --> c["DocumentCreate"]
        base --> p["DocumentPublic"]
    end
```

SQLModel uses SQLAlchemy inside, so what you learn in v3 also works in v4.

## LangGraph

File: [`19_langgraph.py`](../19_langgraph.py)

```mermaid
flowchart TD
    s([START]) --> classify["classify: writes the topic"]
    classify --> choose{"choose_node"}
    choose -->|math| math["answer_math"]
    choose -->|general| general["answer_general"]
    math --> e([END])
    general --> e
```

The **state** is a dict that travels through the graph. Each **node** returns only what changed.

## Agentic RAG

File: [`20_agentic_rag.py`](../20_agentic_rag.py)

RAG searches your documents first and answers only with what it found. **Agentic** means that it
checks the results and can try again.

```mermaid
flowchart TD
    s([START]) --> retrieve["retrieve: search the documents"]
    retrieve --> check{"Found something?"}
    check -->|yes| generate["generate: answer with the sources"]
    check -->|"no, and less than 2 searches"| rewrite["rewrite: try other words"]
    rewrite --> retrieve
    check -->|"no, after 2 searches"| give["give_up: I could not find that"]
    generate --> e([END])
    give --> e
```

In this course the AI is simulated. In a real app, `retrieve` would use embeddings with pgvector,
and `rewrite` and `generate` would call an LLM.
