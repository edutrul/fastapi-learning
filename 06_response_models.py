"""Level 06 - Response models: control exactly what your API sends back."""

from fastapi import FastAPI, status
from pydantic import BaseModel

app = FastAPI(title="Level 06 - Response Models")


class UserCreate(BaseModel):  # what the client sends
    username: str
    password: str
    bio: str | None = None


class UserPublic(BaseModel):  # what the client gets back: no password!
    id: int
    username: str
    bio: str | None = None


# Plain text passwords are only for this demo. Level 14 hashes them.
users: list[dict] = []


# We return the full user, but response_model removes everything
# that is not in UserPublic. 201 means "created".
@app.post("/users", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate):
    new_user = {"id": len(users) + 1, **user.model_dump()}
    users.append(new_user)
    print(f"{list(new_user)=}")  # password is here, but not in the response

    # We return a dict and FastAPI turns it into UserPublic. This does the same by hand:
    #     return UserPublic(**new_user)
    # Both give an error if the data is wrong (for example, no username).
    # The benefit of doing it by hand: PyCharm knows the type and can help you.
    return new_user


# exclude_none hides the fields that are None (try a user without bio)
@app.get("/users", response_model=list[UserPublic], response_model_exclude_none=True)
def get_users():
    return users


# 204 means "it worked and there is nothing to send back"
@app.delete("/users", status_code=status.HTTP_204_NO_CONTENT)
def delete_users():
    users.clear()
