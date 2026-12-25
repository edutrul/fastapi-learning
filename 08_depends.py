"""Level 08 - Dependency injection: FastAPI runs a function and gives you its result."""

from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException

app = FastAPI(title="Level 08 - Depends")


# 1. Reuse the same parameters in many endpoints
def pagination(skip: int = 0, limit: int = 10) -> dict:
    return {"skip": skip, "limit": limit}


Pagination = Annotated[dict, Depends(pagination)]


@app.get("/documents")
def get_documents(page: Pagination):
    return {"page": page}


@app.get("/authors")
def get_authors(page: Pagination):
    return {"page": page}


# 2. A dependency can need another one: require_admin -> get_user
# X-User is only a demo: anyone can write any name. Real login is in level 14.
def get_user(x_user: Annotated[str | None, Header()] = None) -> str:
    print("type(x_user)", type(x_user))
    print("x_user", x_user)
    if x_user is None:
        raise HTTPException(status_code=401, detail="Send the X-User header")
    return x_user


def require_admin(user: Annotated[str, Depends(get_user)]) -> str:
    if user != "admin":
        raise HTTPException(status_code=403, detail="Admins only")
    return user


@app.get("/me")
def get_me(user: Annotated[str, Depends(get_user)]):
    return {"user": user}


@app.get("/admin")
def get_admin(user: Annotated[str, Depends(require_admin)]):
    return {"message": f"Welcome {user}"}


# 3. With yield: open something, lend it to the endpoint, always close it
def get_db():
    print("open connection")
    try:
        yield {"status": "connected"}  # a fake connection
    finally:
        print("close connection")


@app.get("/db")
def use_db(db: Annotated[dict, Depends(get_db)]):
    print("using connection")
    return db
