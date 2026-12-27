[← Back to the course](../README.md)

# Atlas

The whole course in a few drawings. Start here, then go to the page you need:

| Page | What it has |
|---|---|
| **Atlas** (this page) | The big picture |
| [Details](details.md) | One drawing for each important idea |
| [If you come from Java](from-java.md) | Spring Boot and Hibernate, side by side with FastAPI |
| [If you come from Drupal](from-drupal.md) | Routes, services, hooks and entities, side by side with FastAPI |

## 1. The map of the 20 levels

Each group uses what you learned in the one before.

```mermaid
flowchart TD
    P["<b>Python first</b><br/>00 Pydantic, Annotated, yield"]
    H["<b>The HTTP basics</b><br/>01 Hello world and ASGI<br/>02 HTTP methods<br/>03 Path params<br/>04 Query params<br/>05 Body with Pydantic<br/>06 Response models<br/>07 Errors"]
    C["<b>How FastAPI works inside</b><br/>08 Depends<br/>09 Async<br/>10 Lifespan<br/>11 Middleware"]
    D["<b>Data</b><br/>12 PostgreSQL and pool<br/>13 Alembic"]
    F["<b>Features of a real app</b><br/>14 Auth<br/>15 Background tasks<br/>16 Streaming and SSE<br/>17 Testing"]
    A["<b>A big app</b><br/>18 Modular: v1, v2, v3, v4"]
    I["<b>AI flows</b><br/>19 LangGraph<br/>20 Agentic RAG"]
    P --> H --> C
    C --> D
    C --> F
    D -->|v3 and v4| A
    F --> A
    C --> I
```

## 2. The life of a request

Every request takes this path. Each level explains one of the boxes.

```mermaid
flowchart TD
    client(["Client: browser, .http file, React"]) -->|request| uvicorn["uvicorn: the server"]
    uvicorn --> mw["Middleware: before (level 11)"]
    mw --> route{"Is there a route? (02, 03)"}
    route -->|no| e404["404 Not Found"]
    route -->|"yes, with another method"| e405["405 Method Not Allowed"]
    route -->|yes| dep["Depends + validation (04, 05, 08, 14)"]
    dep -->|no valid token| e401["401"]
    dep -->|not allowed| e403["403"]
    dep -->|wrong data| e422["422"]
    dep -->|all good| endpoint["Your endpoint function"]
    endpoint -->|raises an error| handler["HTTPException or exception_handler (07)"]
    endpoint -->|returns data| model["Response model: decides what goes out (06)"]
    e404 & e405 & e401 & e403 & e422 & handler & model --> after["Middleware: after (level 11)"]
    after -->|response| client2(["Client"])
```

## 3. What lives for how long

The question that clears up most of the confusion between levels 08, 10 and 11: **when does it run?**

```mermaid
flowchart LR
    subgraph server["Once per server"]
        start["lifespan: before yield"] --> serving
        subgraph serving["For every request"]
            before["middleware: before"] --> chosen
            subgraph chosen["Only in the endpoints that ask for it"]
                d["Depends"] --> e["endpoint"] --> dc["Depends: after yield"]
            end
            chosen --> afterm["middleware: after"]
        end
        serving --> stop["lifespan: after yield"]
    end
```

The arrows are simplified: with `yield`, the cleanup of a dependency can run after the response is sent.

| Tool | Runs | Good for |
|---|---|---|
| `lifespan` | Once per server | Database pools, AI models |
| Middleware | Every request, even a 404 | Logs, request IDs, CORS |
| `Depends` | Only where you ask for it | The user, permissions, a database session |

## 4. A real app: level 18 v3

```mermaid
flowchart LR
    client(["Client"]) -->|JSON| router["router.py: HTTP"]
    router --> service["service.py: rules"]
    service --> repository["repository.py: data"]
    repository --> orm["SQLAlchemy"]
    orm -->|SQL| db[("PostgreSQL")]
    schemas["schemas.py: the JSON"] -.-> router
    models["models.py: the tables"] -.-> repository
    models -.-> alembic["Alembic: migrations"]
    alembic -->|"CREATE, ALTER"| db
```

Each file has one job, so changing the database only touches the bottom of the drawing.
