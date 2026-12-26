"""Level 14 - Authentication (who are you?) and authorization (what can you do?).

1. POST /token with username and password -> you get a token (JWT)
2. Send it in every request:  Authorization: Bearer <token>

In /docs, click the "Authorize" button. Demo users: ana (admin) and luis (user).
"""

import os
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pwdlib import PasswordHash

app = FastAPI(title="Level 14 - Auth")

# Whoever knows this key can create valid tokens, so never write it in the code.
# Without SECRET_KEY we make a random one: old tokens stop working after a restart.
SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
ALGORITHM = "HS256"

password_hash = PasswordHash.recommended()

# We save the hash, never the password. A hash cannot be turned back into the password.
DEMO_PASSWORD = "demo-only"
users = {
    "ana": {"username": "ana", "role": "admin", "hash": password_hash.hash(DEMO_PASSWORD)},
    "luis": {"username": "luis", "role": "user", "hash": password_hash.hash(DEMO_PASSWORD)},
}


# Empty Depends() is a shortcut: FastAPI calls the class on its left. Same as
# Annotated[OAuth2PasswordRequestForm, Depends(OAuth2PasswordRequestForm)]
# It reads username and password from the form. Only use it empty with a class.
@app.post("/token")
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = users.get(form.username)
    if user is None or not password_hash.verify(form.password, user["hash"]):
        # The same message for both cases: don't reveal which usernames exist
        raise HTTPException(status_code=401, detail="Wrong username or password")

    # A JWT is signed, not encrypted: anyone can read it, so don't put secrets inside
    payload = {"sub": user["username"], "exp": datetime.now(UTC) + timedelta(minutes=30)}
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return {"access_token": token, "token_type": "bearer"}


# On each request: reads the token from the Authorization header.
# No token -> 401 "Not authenticated" (FastAPI raises it, not our code).
# tokenUrl is only for the Authorize button in /docs: it must match @app.post("/token").
# It never calls /token by itself.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


# Authentication: 401 = "I don't know who you are"
# With only `token: str`, FastAPI would look for it in the URL: /me?token=...
def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:  # changed, expired, or not a token
        raise HTTPException(status_code=401, detail="Invalid token")
    user = users.get(payload.get("sub"))
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user


CurrentUser = Annotated[dict, Depends(get_current_user)]


# Authorization: 403 = "I know who you are, but you can't do this"
def require_admin(user: CurrentUser) -> dict:
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admins only")
    return user


@app.get("/me")
def get_me(user: CurrentUser):
    return {"username": user["username"], "role": user["role"]}


@app.get("/admin")
def get_admin(user: Annotated[dict, Depends(require_admin)]):
    return {"message": f"Welcome {user['username']}"}
