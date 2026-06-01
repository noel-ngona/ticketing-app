import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock

from application.dtos.auth import LoginOutputDTO
from domain.exceptions.auth import InvalidCredentials, TokenRevoked
from main import app
from presentation.dependencies import (
    get_login_use_case,
    get_logout_use_case,
    get_refresh_token_use_case,
)


@pytest.fixture(autouse=True)
def clear_overrides():
    yield
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_login_returns_200_and_tokens(client: AsyncClient):
    mock = AsyncMock()
    mock.execute.return_value = LoginOutputDTO(
        access_token="acc", refresh_token="ref"
    )
    app.dependency_overrides[get_login_use_case] = lambda: mock

    response = await client.post(
        "/auth/login", json={"email": "user@example.com", "password": "secret"}
    )

    assert response.status_code == 200
    assert response.json()["access_token"] == "acc"
    assert response.json()["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_returns_401_when_credentials_invalid(client: AsyncClient):
    mock = AsyncMock()
    mock.execute.side_effect = InvalidCredentials("bad creds")
    app.dependency_overrides[get_login_use_case] = lambda: mock

    response = await client.post(
        "/auth/login", json={"email": "bad@example.com", "password": "wrong"}
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_returns_200_and_new_tokens(client: AsyncClient):
    mock = AsyncMock()
    mock.execute.return_value = LoginOutputDTO(
        access_token="new.acc", refresh_token="new.ref"
    )
    app.dependency_overrides[get_refresh_token_use_case] = lambda: mock

    response = await client.post(
        "/auth/refresh", json={"refresh_token": "old.token"}
    )

    assert response.status_code == 200
    assert response.json()["access_token"] == "new.acc"


@pytest.mark.asyncio
async def test_logout_returns_204_on_success(client: AsyncClient):
    mock = AsyncMock()
    app.dependency_overrides[get_logout_use_case] = lambda: mock

    response = await client.post(
        "/auth/logout", json={"refresh_token": "some.token"}
    )

    assert response.status_code == 204


@pytest.mark.asyncio
async def test_logout_returns_401_when_token_revoked(client: AsyncClient):
    mock = AsyncMock()
    mock.execute.side_effect = TokenRevoked("already revoked")
    app.dependency_overrides[get_logout_use_case] = lambda: mock

    response = await client.post(
        "/auth/logout", json={"refresh_token": "some.token"}
    )

    assert response.status_code == 401
