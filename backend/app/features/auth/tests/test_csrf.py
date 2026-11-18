"""Test chống CSRF double-submit cookie (`csrf.py`) trên một app tối giản, không cần DB."""

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.core.errors import register_exception_handlers
from app.features.auth.csrf import csrf_protect


@pytest.fixture
def client() -> TestClient:
    app = FastAPI(dependencies=[Depends(csrf_protect)])
    register_exception_handlers(app)

    @app.get("/api/v1/data")
    async def read_data() -> dict[str, bool]:
        return {"ok": True}

    @app.post("/api/v1/data")
    async def write_data() -> dict[str, bool]:
        return {"ok": True}

    @app.post("/api/v1/auth/login")
    async def login() -> dict[str, bool]:
        return {"ok": True}

    return TestClient(app)


SESSION = "access_token=jwt; csrf_token=abc"


def test_safe_method_needs_no_token(client: TestClient) -> None:
    assert client.get("/api/v1/data", headers={"Cookie": SESSION}).status_code == 200


def test_write_without_session_cookie_is_allowed(client: TestClient) -> None:
    assert client.post("/api/v1/data").status_code == 200  # không dựa vào cookie nên không có rủi ro CSRF


def test_write_with_session_but_no_header_is_rejected(client: TestClient) -> None:
    response = client.post("/api/v1/data", headers={"Cookie": SESSION})
    assert response.status_code == 403
    assert response.json()["code"] == "CSRF_FAILED"


def test_write_with_wrong_header_is_rejected(client: TestClient) -> None:
    response = client.post("/api/v1/data", headers={"Cookie": SESSION, "X-CSRF-Token": "sai"})
    assert response.status_code == 403


def test_write_with_matching_header_is_allowed(client: TestClient) -> None:
    response = client.post("/api/v1/data", headers={"Cookie": SESSION, "X-CSRF-Token": "abc"})
    assert response.status_code == 200


def test_login_is_exempt_even_with_stale_cookies(client: TestClient) -> None:
    assert client.post("/api/v1/auth/login", headers={"Cookie": SESSION}).status_code == 200
