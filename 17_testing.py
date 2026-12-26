"""Level 17 - Testing with pytest and HTTPX. No server needed!

Run:  uv run pytest 17_testing.py -v

These tests check the apps from levels 07 and 08.
"""

from copy import deepcopy
from importlib import import_module

import pytest
from fastapi.testclient import TestClient
from httpx import ASGITransport, AsyncClient

# This file has no endpoints: it borrows the apps from these two files.
# A normal `import 07_errors` is not valid Python because the name starts with a number
errors = import_module("07_errors")
depends = import_module("08_depends")


# A fixture prepares something for each test. Here: a client and clean data,
# so one test can never break another. Before yield = prepare, after yield = clean up.
# A test gets it by name: def test_...(client)
@pytest.fixture
def client():
    original = deepcopy(errors.documents)
    yield TestClient(errors.app)
    errors.documents.clear()
    errors.documents.update(original)


# 1. The basic test: do something, then `assert` what you expect
# "/documents/1" is an endpoint of 07_errors.py. TestClient calls the app directly,
# so there is no http://127.0.0.1:8001 here.
def test_get_document(client):
    response = client.get("/documents/1")
    assert response.status_code == 200
    assert response.json()["title"] == "First doc"


def test_create_document_removes_spaces(client):
    response = client.post("/documents", json={"title": "  New doc  "})
    assert response.status_code == 201
    assert response.json()["title"] == "New doc"


# These three are almost the same: only the body and the expected status change
# json= sends the dictionary as the JSON body of the request
def test_blank(client):
    response = client.post("/documents", json={"title": "   "})
    assert response.status_code == 422


def test_missing(client):
    response = client.post("/documents", json={})
    assert response.status_code == 422


def test_already_exists(client):
    response = client.post("/documents", json={"title": "First doc"})
    assert response.status_code == 409


# 2. The same three tests in one function. It works like a "for each" over a list of
# tuples: pytest runs the function once per row, and each row counts as its own test.
@pytest.mark.parametrize(
    ("body", "expected_status"),           # the column titles
    [
        ({"title": "   "}, 422),           # row 1
        ({}, 422),                         # row 2
        ({"title": "First doc"}, 409),     # row 3
    ],
)
def test_create_document_errorsv2(client, body, expected_status):
    response = client.post("/documents", json=body)
    assert response.status_code == expected_status


# The short version. Test the errors too, not only the happy path!
@pytest.mark.parametrize(
    ("body", "expected_status"),
    [
        ({"title": "   "}, 422),  # blank
        ({}, 422),  # missing
        ({"title": "First doc"}, 409),  # already exists
    ],
)
def test_create_document_errors(client, body, expected_status):
    assert client.post("/documents", json=body).status_code == expected_status


# 3. Replace a dependency: pretend that an admin is logged in
# The lambda replaces the whole get_user function: no header and no login needed.
# require_admin is still the real one, so with lambda: "luis" we would get a 403.
def test_admin_with_fake_user():
    depends.app.dependency_overrides[depends.get_user] = lambda: "admin"
    try:
        response = TestClient(depends.app).get("/admin")  # no X-User header
        assert response.status_code == 200
    finally:  # always remove the fake, even if the test fails
        depends.app.dependency_overrides.clear()


# 4. Async test: useful when the test itself needs `await`, for example to also check
# an async database. For everything else, TestClient is enough.
@pytest.mark.anyio  # pytest can't run an `async def` test without this
async def test_get_document_async():
    # Send the requests to the app, not to the network. "http://test" is a made-up address.
    transport = ASGITransport(app=errors.app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/documents/999")
    assert response.status_code == 404


# The anyio plugin looks for a fixture with exactly this name, to know which async
# library runs the async tests. FastAPI apps normally run on asyncio.
@pytest.fixture
def anyio_backend():
    return "asyncio"
