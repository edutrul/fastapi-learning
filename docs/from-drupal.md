[← Back to the course](../README.md) · [Atlas](README.md) · [Details](details.md)

# If you come from Drupal

For people who know modern Drupal: routes, services, hooks and entities.
The big picture is in the [Atlas](README.md).

## The same request, side by side

```mermaid
flowchart LR
    subgraph drupal["Drupal"]
        direction TB
        a1["index.php"] --> a2["HTTP middleware, event subscribers"] --> a3["MODULE.routing.yml"]
        a3 --> a4["Controller"] --> a5["Service"] --> a6["Entity API"] --> a7[("Database")]
    end
    subgraph fast["FastAPI, level 18 v3"]
        direction TB
        b1["uvicorn"] --> b2["Middleware"] --> b3["@router.get"]
        b3 --> b4["Function in router.py"] --> b5["service.py"] --> b6["repository.py + SQLAlchemy"] --> b7[("PostgreSQL")]
    end
    drupal ~~~ fast
```

## Dictionary

| Drupal | Here | Level |
|---|---|---|
| `MODULE.routing.yml` | `@app.get("/documents")` | 02 |
| `{node}` in the path | `{doc_id}` in the path | 03 |
| `$request->query->get('page')` | A normal parameter: `page: int = 1` | 04 |
| Validation constraints | Pydantic | 05 |
| `new JsonResponse($data)` | `return data` | 05, 06 |
| `throw new NotFoundHttpException()` | `raise HTTPException(status_code=404)` | 07 |
| `services.yml` + `create()` | `Depends` | 08 |
| Event subscriber, HTTP middleware | Middleware | 11 |
| `hook_update_N()` + `drush updb` | Alembic: `upgrade head` | 13 |
| `_permission` in the route | `Depends(require_admin)` | 14 |
| Queue API | Celery, ARQ or Dramatiq | 15 |
| PHPUnit, `@dataProvider` | pytest, `parametrize` | 17 |
| `setUp()` and `tearDown()` | A fixture with `yield` | 17 |
| A custom module | A folder with its `router.py` | 18 |
| Entity API | SQLAlchemy | 18 v3 |
| Entity reference, `target_id` | `ForeignKey`, `author_id` | 18 v3 |
| `composer.json` | `pyproject.toml` | |
| `use Drupal\my_module\Service` | `from ..authors.service import AuthorService` | 18 |

## The surprise: the app stays alive

In PHP, everything is born and dies with each request. FastAPI starts **once** and keeps answering.

```mermaid
flowchart LR
    subgraph php["PHP: each request starts from zero"]
        direction TB
        p1["request 1: boot, answer, forget"]
        p2["request 2: boot, answer, forget"]
        p3["request 3: boot, answer, forget"]
        p1 ~~~ p2 ~~~ p3
    end
    subgraph py["FastAPI: one process that stays alive"]
        direction TB
        s["starts once: lifespan"] --> r1["request 1"] --> r2["request 2"] --> r3["request 3"]
    end
    php ~~~ py
```

This changes three things:

- **A global variable is shared by all the users.** In level 07, `documents` keeps its data between
  requests. Never save the current user in a global: use `Depends` or `request.state`.
- **You can keep expensive things open**, like a database pool or an AI model. That is `lifespan`.
- **The memory is lost when the server restarts.** If it matters, save it in PostgreSQL.

## Services: YAML or Python

Drupal reads `services.yml`:

```yaml
services:
  my_module.document_service:
    class: Drupal\my_module\DocumentService
    arguments: ['@my_module.document_repository', '@my_module.author_service']
```

FastAPI reads your functions:

```python
def get_document_service(
    session: SessionDep, author_service: AuthorServiceDep
) -> DocumentService:
    return DocumentService(DocumentRepository(session), author_service)
```

```mermaid
flowchart LR
    subgraph d["Drupal"]
        direction TB
        yml["services.yml"] --> container["Service container"] --> dc["Controller"]
    end
    subgraph f["FastAPI"]
        direction TB
        fn["Functions with Depends"] --> solver["FastAPI builds the chain"] --> ep["Endpoint"]
    end
    d ~~~ f
```

In both cases, the service lives for one request. The difference is that FastAPI has no global
container and no `\Drupal::service()`: you ask for what you need in the parameters.

## Update hooks or Alembic

```mermaid
flowchart LR
    subgraph d["Drupal: drush updb"]
        direction TB
        h1["my_module_update_10001"] --> h2["my_module_update_10002"]
    end
    subgraph a["Alembic: upgrade head"]
        direction TB
        m1["0001_create_notes"] --> m2["0002_add_published"]
        m2 -.->|"downgrade -1"| m1
    end
    d ~~~ a
```

- Drupal saves the version of each module. Alembic saves it in the `alembic_version` table.
- Alembic can **go back**, but be careful: `downgrade` can delete data.
- `--autogenerate` compares your classes with the database and writes the migration for you.

## Entities

```php
$node = Node::create(['type' => 'article', 'title' => 'First doc']);
$node->save();
$node->id();
```

```python
row = DocumentTable(title="First doc", content="Hello")
session.add(row)
session.commit()
row.id
```

| Drupal | SQLAlchemy |
|---|---|
| `Node::load(1)` | `session.get(DocumentTable, 1)` |
| `$node->set('title', 'New')` | `row.title = "New"` |
| `$node->save()` | `session.commit()` |
| `$node->delete()` | `session.delete(row)` and `commit()` |
| `$node->field_author->target_id` | `row.author_id` |
| `$node->field_author->entity` | `row.author` |
| `\Drupal::entityQuery('node')` | `select(DocumentTable)` |

## Watch out

- **There is no admin, no roles screen and no cache.** FastAPI is only the API: you add what you need.
- **There is no HTML and no render arrays.** You return data, and React or another client draws it.
- **Access is not checked by default.** A route without `Depends(...)` is open to everybody.
- **`BackgroundTasks` is not the Queue API.** It doesn't save the pending jobs. If the server stops,
  they are lost.
