"""Level 21 - Reading with a SQLAlchemy session, next to Drupal.

First start the database:  docker compose up -d --wait
Then open http://127.0.0.1:8001/docs

session.scalar(query)    one value or object, None when there are no rows
session.scalars(query)   many values, one column
session.execute(query)   many rows, several columns (the generic one)
session.get(Model, id)   search by primary key

select() only writes the query. It reaches the database when you give it to the session.
echo=True prints the SQL in the console, so you can compare it with the comments.

The underscore in _as_dict means "for internal use in this file". It is only a convention,
like _mymodule_helper() in Drupal. It is not like `private` in a PHP class: nothing stops you.
"""

import os
from collections.abc import Iterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import create_engine, func, select, text
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://learning:learning@127.0.0.1:5433/learning")
engine = create_engine(
    DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1), echo=True
)


class Base(DeclarativeBase):
    pass


class Node(Base):
    # Its own table, so it does not touch the tables of the other levels.
    __tablename__ = "level21_nodes"

    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[str]
    title: Mapped[str]


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create the table and three example rows, only the first time."""
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        if session.scalar(select(func.count()).select_from(Node)) == 0:
            session.add_all(
                [
                    Node(type="article", title="Hello"),
                    Node(type="article", title="World"),
                    Node(type="page", title="About"),
                ]
            )
            session.commit()
    yield


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]

app = FastAPI(title="Level 21 - Session", lifespan=lifespan)


def _as_dict(node: Node) -> dict:
    return {"id": node.id, "type": node.type, "title": node.title}


@app.get("/nodes/count")
def count_nodes(session: SessionDep) -> int:
    """scalar: a single number.

    SQL:    SELECT count(*) FROM level21_nodes;
    Drupal: $database->select('level21_nodes', 'n')->countQuery()->execute()->fetchField();
    """
    return session.scalar(select(func.count()).select_from(Node))


@app.get("/nodes/titles")
def titles(session: SessionDep) -> list[str]:
    """scalars: many values of one column.

    SQL:    SELECT title FROM level21_nodes ORDER BY id;
    Drupal: $database->select('level21_nodes', 'n')->fields('n', ['title'])
              ->orderBy('n.id')->execute()->fetchCol();
    """
    return list(session.scalars(select(Node.title).order_by(Node.id)))


@app.get("/nodes/types")
def per_type(session: SessionDep) -> list[dict]:
    """execute: rows with several columns.

    SQL:    SELECT type, count(*) FROM level21_nodes GROUP BY type ORDER BY type;
    Drupal: $query = $database->select('level21_nodes', 'n')->fields('n', ['type']);
            $query->addExpression('COUNT(*)', 'total');
            $query->groupBy('n.type')->orderBy('n.type')->execute()->fetchAll();
    """
    query = select(Node.type, func.count()).group_by(Node.type).order_by(Node.type)
    return [{"type": type_, "total": total} for type_, total in session.execute(query)]


@app.get("/nodes/raw")
def raw_sql(session: SessionDep, type: str = "article") -> list[dict]:
    """execute with raw SQL. The value goes apart, in :type, never glued into the string.

    SQL:    SELECT * FROM level21_nodes WHERE type = 'article' ORDER BY id;
    Drupal: $database->query('SELECT * FROM {level21_nodes} WHERE type = :type ORDER BY id',
              [':type' => $type])->fetchAll();
    """
    query = text("SELECT * FROM level21_nodes WHERE type = :type ORDER BY id")
    return [dict(row) for row in session.execute(query, {"type": type}).mappings()]


@app.get("/nodes/{node_id}")
def one_node(node_id: int, session: SessionDep) -> dict:
    """get: one object by its primary key. Try 1, then 999.

    SQL:    SELECT * FROM level21_nodes WHERE id = 1;
    Drupal: \\Drupal::entityTypeManager()->getStorage('node')->load($nid);
    """
    node = session.get(Node, node_id)
    if node is None:
        raise HTTPException(status_code=404, detail="Node not found")
    return _as_dict(node)


@app.get("/nodes")
def find_node(session: SessionDep, title: str = "Hello") -> dict:
    """scalar: the first object that matches, or None. It is session.execute(query).scalar().

    SQL:    SELECT * FROM level21_nodes WHERE title = 'Hello';
    Drupal: $database->select('level21_nodes', 'n')->fields('n')
              ->condition('n.title', $title)->execute()->fetchObject();
    """
    node = session.scalar(select(Node).where(Node.title == title))
    if node is None:
        raise HTTPException(status_code=404, detail="Node not found")
    return _as_dict(node)
