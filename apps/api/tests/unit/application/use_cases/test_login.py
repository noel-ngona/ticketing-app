import uuid
from unittest.mock import AsyncMock, MagicMock

import pytest

from application.dtos.auth import LoginInputDTO
from application.ports.token_service import TokenPair
from application.use_cases.login import LoginUseCase
from domain.entities.user import User
from domain.exceptions.auth import InactiveUser, InvalidCredentials


def _make_user(is_active: bool = True) -> User:
    return User(
        id=uuid.uuid4(),
        email="user@example.com",
        hashed_password="hashed",
        full_name="Test User",
        is_active=is_active,
    )


def _make_use_case(user: User | None, password_matches: bool = True) -> LoginUseCase:
    user_repo = AsyncMock()
    user_repo.get_by_email.return_value = user

    token_repo = AsyncMock()

    password_hasher = MagicMock()
    password_hasher.verify.return_value = password_matches

    token_service = MagicMock()
    token_service.create_token_pair.return_value = TokenPair(
        access_token="access.jwt",
        refresh_token="refresh.jwt",
        refresh_jti=uuid.uuid4(),
    )

    return LoginUseCase(
        user_repo=user_repo,
        token_repo=token_repo,
        password_hasher=password_hasher,
        token_service=token_service,
    )


@pytest.mark.asyncio
async def test_login_returns_tokens_when_credentials_are_valid():
    use_case = _make_use_case(_make_user())
    result = await use_case.execute(
        LoginInputDTO(email="user@example.com", password="secret")
    )
    assert result.access_token == "access.jwt"
    assert result.refresh_token == "refresh.jwt"
    assert result.token_type == "bearer"


@pytest.mark.asyncio
async def test_login_raises_invalid_credentials_when_user_not_found():
    use_case = _make_use_case(user=None)
    with pytest.raises(InvalidCredentials):
        await use_case.execute(
            LoginInputDTO(email="ghost@example.com", password="secret")
        )


@pytest.mark.asyncio
async def test_login_raises_invalid_credentials_when_password_wrong():
    use_case = _make_use_case(_make_user(), password_matches=False)
    with pytest.raises(InvalidCredentials):
        await use_case.execute(
            LoginInputDTO(email="user@example.com", password="wrong")
        )


@pytest.mark.asyncio
async def test_login_raises_inactive_user_when_account_disabled():
    use_case = _make_use_case(_make_user(is_active=False))
    with pytest.raises(InactiveUser):
        await use_case.execute(
            LoginInputDTO(email="user@example.com", password="secret")
        )


@pytest.mark.asyncio
async def test_login_stores_hashed_refresh_token_not_raw():
    user = _make_user()
    token_repo = AsyncMock()
    user_repo = AsyncMock()
    user_repo.get_by_email.return_value = user
    password_hasher = MagicMock()
    password_hasher.verify.return_value = True
    token_service = MagicMock()
    token_service.create_token_pair.return_value = TokenPair(
        access_token="acc", refresh_token="raw_refresh_token", refresh_jti=uuid.uuid4()
    )
    use_case = LoginUseCase(
        user_repo=user_repo,
        token_repo=token_repo,
        password_hasher=password_hasher,
        token_service=token_service,
    )
    await use_case.execute(LoginInputDTO(email="user@example.com", password="secret"))

    saved_token = token_repo.save.call_args[0][0]
    assert saved_token.token_hash != "raw_refresh_token"
    assert len(saved_token.token_hash) == 64  # SHA-256 hex digest
