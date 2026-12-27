[← Back to the course](../README.md) · [Atlas](README.md) · [Details](details.md)

# If you come from Java

For people who know Spring Boot and Hibernate. The ideas are the same, with less ceremony.
The big picture is in the [Atlas](README.md).

## The same request, side by side

```mermaid
flowchart LR
    subgraph spring["Spring Boot"]
        direction TB
        a1["Tomcat"] --> a2["Filter"] --> a3["@RestController"]
        a3 --> a4["@Service"] --> a5["Repository"] --> a6["Hibernate"] --> a7[("Database")]
    end
    subgraph fast["FastAPI, level 18 v3"]
        direction TB
        b1["uvicorn"] --> b2["Middleware"] --> b3["router.py"]
        b3 --> b4["service.py"] --> b5["repository.py"] --> b6["SQLAlchemy"] --> b7[("PostgreSQL")]
    end
    spring ~~~ fast
```

## Dictionary

| Java | Here | Level |
|---|---|---|
| Tomcat | uvicorn | 01 |
| `@GetMapping("/documents/{id}")` | `@app.get("/documents/{doc_id}")` | 02, 03 |
| `@RequestParam` | A normal parameter: `limit: int = 10` | 04 |
| `@RequestBody` + `@Valid` | A Pydantic model as parameter | 05 |
| DTO or `record` | `BaseModel` | 05, 06 |
| `@ControllerAdvice` + `@ExceptionHandler` | `@app.exception_handler` | 07, 18 v2 |
| `@Autowired`, constructor injection | `Depends` | 08 |
| `@PostConstruct` / `@PreDestroy` | `lifespan`, before and after `yield` | 10 |
| `Filter` | Middleware | 11 |
| HikariCP | `AsyncConnectionPool`, or SQLAlchemy's engine | 12, 18 v3 |
| Flyway, Liquibase | Alembic | 13 |
| Spring Security | `OAuth2PasswordBearer` + `Depends` | 14 |
| `@Async` | `BackgroundTasks` | 15 |
| `SseEmitter` | `EventSourceResponse` | 16 |
| JUnit, `@ParameterizedTest` | pytest, `parametrize` | 17 |
| `@MockitoBean` | `dependency_overrides` | 17 |
| `@RestController` in its own package | `APIRouter` in its own folder | 18 |
| `pom.xml`, `build.gradle` | `pyproject.toml` | |
| try-with-resources | `with` | 00 |

## The surprise: how long an object lives

In Spring, a `@Service` is a singleton by default. With `Depends`, the function runs again in
**each request**, and its result is shared only inside that request.

```mermaid
flowchart LR
    subgraph s["Spring: one for the whole app"]
        direction TB
        r1["request 1"] --> bean["DocumentService"]
        r2["request 2"] --> bean
    end
    subgraph f["FastAPI: one per request"]
        direction TB
        q1["request 1"] --> o1["DocumentService A"]
        q2["request 2"] --> o2["DocumentService B"]
    end
    s ~~~ f
```

Do you want a singleton? Create it in `lifespan`, or once when the module loads, like `engine`
in [`18_modular_v3/app/database.py`](../18_modular_v3/app/database.py).

There is no component scan either. You write who needs what:

```python
def get_author_service(session: SessionDep) -> AuthorService:
    return AuthorService(AuthorRepository(session))
```

## Hibernate and SQLAlchemy

| Hibernate / JPA | SQLAlchemy (18 v3) |
|---|---|
| `@Entity` | `class AuthorTable(Base)` |
| `@Id @GeneratedValue` | `mapped_column(primary_key=True)` |
| `Session`, `EntityManager` | `Session` |
| `persist()` | `session.add()` |
| `find()` | `session.get()` |
| `merge()` | `session.merge()` |
| `@ManyToOne` | `relationship()` |
| `FetchType.EAGER` / `LAZY` | `lazy="joined"` / `lazy="select"` |
| JPQL, HQL, Criteria | `select(...)` |
| `show_sql=true` | `echo=True` |
| `@Transactional` | You call `session.commit()` |

The life of an object is almost the same, with other names:

```mermaid
stateDiagram-v2
    transient: transient (only in Python)
    pending: pending (waiting)
    persistent: persistent (Hibernate says managed)
    detached: detached
    [*] --> transient: AuthorTable(...)
    transient --> pending: session.add()
    pending --> persistent: flush or commit, INSERT
    persistent --> detached: the session closes
    persistent --> deleted: delete() and commit
```

While it is persistent, just change a field: `row.name = "Beto"`. The `UPDATE` goes out at the
`commit`, the same dirty checking that Hibernate does.

The old problems came along too:

- **N+1 queries.** A list that loads each author separately. `echo=True` shows it, and
  `lazy="joined"` fixes it.
- **`LazyInitializationException`** is called `DetachedInstanceError` here.
- **When the ORM gets in the way, write SQL.** Use `text("SELECT ...")` with the same session, and
  always pass the values as parameters. It stays inside `repository.py`.

## Threads

Classic Spring MVC uses one thread per request. FastAPI has two ways:

```mermaid
flowchart TD
    q{"How did you write the endpoint?"} -->|def| t["It runs in a thread, like Spring MVC"]
    q -->|async def| l["It runs in the event loop, one thread for everybody"]
    l --> w["Never block here: no time.sleep, no slow call without await"]
```

It is closer to WebFlux, but `await` reads like normal code. See
[Async: what blocks the server](details.md#async-what-blocks-the-server).

## Watch out

- **Type hints are not checked by Python.** `x: int = "hello"` runs. Pydantic and FastAPI are the
  ones that check them, at the edges of your app.
- **`self` is written by hand** in every method. It is `this`.
- **No `private`.** `_check_rules` with `_` only means "please don't use this from outside".
- **No `new`.** `AuthorService(repository)` creates the object.
