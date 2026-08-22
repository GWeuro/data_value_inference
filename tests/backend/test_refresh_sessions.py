import time

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.v1.routes_auth import get_session
from app.core.security import decode_access_token, hash_password
from app.db.session import Base
from app.main import app
from app.models.user import User


@pytest_asyncio.fixture
async def auth_client():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        session.add(
            User(
                username="demo_user",
                hashed_password=hash_password("demo-password"),
                is_active=True,
            )
        )
        await session.commit()

    async def override_session():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="https://test") as client:
        yield client

    app.dependency_overrides.clear()
    await engine.dispose()


@pytest.mark.asyncio
async def test_login_issues_one_hour_access_token_and_secure_refresh_cookie(auth_client):
    response = await auth_client.post(
        "/api/v1/auth/login",
        json={"username": "demo_user", "password": "demo-password"},
    )

    assert response.status_code == 200
    payload = decode_access_token(response.json()["access_token"])
    assert payload is not None
    assert 3500 <= payload["exp"] - int(time.time()) <= 3600

    set_cookie = response.headers["set-cookie"]
    assert "__Host-dvi_refresh=" in set_cookie
    assert "HttpOnly" in set_cookie
    assert "Secure" in set_cookie
    assert "SameSite=lax" in set_cookie
    assert "Path=/" in set_cookie
    assert "Max-Age=2591999" in set_cookie or "Max-Age=2592000" in set_cookie


@pytest.mark.asyncio
async def test_refresh_rotates_cookie_and_issues_new_access_token(auth_client):
    login_response = await auth_client.post(
        "/api/v1/auth/login",
        json={"username": "demo_user", "password": "demo-password"},
    )
    old_refresh_token = auth_client.cookies.get("__Host-dvi_refresh")

    refresh_response = await auth_client.post("/api/v1/auth/refresh")

    assert login_response.status_code == 200
    assert refresh_response.status_code == 200
    assert auth_client.cookies.get("__Host-dvi_refresh") != old_refresh_token
    payload = decode_access_token(refresh_response.json()["access_token"])
    assert payload is not None
    assert payload["sub"] == "demo_user"
    assert 3500 <= payload["exp"] - int(time.time()) <= 3600


@pytest.mark.asyncio
async def test_replayed_refresh_token_revokes_the_session(auth_client):
    await auth_client.post(
        "/api/v1/auth/login",
        json={"username": "demo_user", "password": "demo-password"},
    )
    old_refresh_token = auth_client.cookies.get("__Host-dvi_refresh")
    await auth_client.post("/api/v1/auth/refresh")
    rotated_refresh_token = auth_client.cookies.get("__Host-dvi_refresh")

    auth_client.cookies.clear()
    replay_response = await auth_client.post(
        "/api/v1/auth/refresh",
        headers={"Cookie": f"__Host-dvi_refresh={old_refresh_token}"},
    )

    assert replay_response.status_code == 401
    assert replay_response.json()["detail"] == "Refresh token reuse detected"
    assert "Max-Age=0" in replay_response.headers["set-cookie"]

    auth_client.cookies.clear()
    revoked_response = await auth_client.post(
        "/api/v1/auth/refresh",
        headers={"Cookie": f"__Host-dvi_refresh={rotated_refresh_token}"},
    )
    assert revoked_response.status_code == 401
    assert revoked_response.json()["detail"] == "Refresh session expired or revoked"


@pytest.mark.asyncio
async def test_logout_revokes_refresh_session(auth_client):
    await auth_client.post(
        "/api/v1/auth/login",
        json={"username": "demo_user", "password": "demo-password"},
    )
    refresh_token = auth_client.cookies.get("__Host-dvi_refresh")

    logout_response = await auth_client.post("/api/v1/auth/logout")
    replay_response = await auth_client.post(
        "/api/v1/auth/refresh",
        headers={"Cookie": f"__Host-dvi_refresh={refresh_token}"},
    )

    assert logout_response.status_code == 204
    assert "Max-Age=0" in logout_response.headers["set-cookie"]
    assert replay_response.status_code == 401
    assert replay_response.json()["detail"] == "Refresh session expired or revoked"
