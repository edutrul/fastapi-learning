# Level 13 - Migrations with Alembic

A migration is a small file that changes your tables. It is like git for your database structure.

Run these from the project folder:

```bash
docker compose up -d --wait                                   # start PostgreSQL

uv run alembic -c 13_alembic/alembic.ini upgrade head         # apply all the migrations
uv run alembic -c 13_alembic/alembic.ini current              # where am I?
uv run alembic -c 13_alembic/alembic.ini history              # list them
uv run alembic -c 13_alembic/alembic.ini downgrade -1         # undo the last one
```

## Create your own

1. Add a column in `models.py`, for example `author: Mapped[str | None]`.
2. Let Alembic write the migration by comparing your models with the database:

   ```bash
   uv run alembic -c 13_alembic/alembic.ini revision --autogenerate -m "add author"
   ```

3. **Read the new file** in `versions/` before you apply it. Autogenerate can make mistakes:
   for example, it sees a renamed column as "delete one, add another", and you would lose the data.
4. Run `upgrade head`.

| File | What it is |
|---|---|
| `models.py` | How you want the tables to be |
| `versions/` | The steps to get there |
| `env.py` | Connects Alembic to your database |
