"""Level 17 - Testing with pytest and HTTPX. No server needed!

Run:  uv run pytest 17_testing.py -v

These tests check the apps from levels 07 and 08.
"""

from copy import deepcopy
from importlib import import_module

import pytest
from fastapi.testclient import TestClient
from httpx import ASGITransport, AsyncClient

# A normal `import 07_errors` is not valid Python because the name starts with a number
errors = import_module("07_errors")
depends = import_module("08_depends")


# A fixture prepares something for each test. Here: a client and clean data,
# so one test can never break another.
@pytest.fixture
def client():
    original = deepcopy(errors.documents)
    yield TestClient(errors.app)
    errors.documents.clear()
    errors.documents.update(original)


# 1. The basic test: do something, then `assert` what you expect
def test_get_document(client):
    response = client.get("/documents/1")
    assert response.status_code == 200
    assert response.json()["title"] == "First doc"


def test_create_document_removes_spaces(client):
    response = client.post("/documents", json={"title": "  New doc  "})
    assert response.status_code == 201
    assert response.json()["title"] == "New doc"


# 2. Same test, different data. Test the errors too, not only the happy path!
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
def test_admin_with_fake_user():
    depends.app.dependency_overrides[depends.get_user] = lambda: "admin"
    try:
        response = TestClient(depends.app).get("/admin")  # no X-User header
        assert response.status_code == 200
    finally:
        depends.app.dependency_overrides.clear()


# 4. Async test: useful when the test itself needs `await`
@pytest.mark.anyio
async def test_get_document_async():
    transport = ASGITransport(app=errors.app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/documents/999")
    assert response.status_code == 404


@pytest.fixture
def anyio_backend():
    return "asyncio"
