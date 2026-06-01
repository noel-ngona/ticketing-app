import hashlib
import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock

import pytest

from application.dtos.auth import RefreshInputDTO
from application.ports.token_service import TokenPair
from application.use_cases.refresh_token import RefreshTokenUseCase
from domain.entities.refresh_token import RefreshToken
from domain.exceptions.auth import TokenExpired, TokenInvalid, TokenRevoked

_RAW_TOKEN = "some.refresh.token"
_TOKEN_HASH = hashlib.sha256(_RAW_TOKEN.encode()).hexdigest()
_USER_ID = uuid.uuid4()


def _make_stored_token(*, revoked: bool = False, expired: bool = False) -> RefreshToken:
    expires = (
        datetime.now(UTC) - timedelta(days=1)
        if expired
        else datetime.now(UTC) + timedelta(days=30)
    )
    return RefreshToken(
        id=uuid.uuid4(),
        user_id=_USER_ID,
        token_hash=_TOKEN_HASH,
        expires_at=expires,
        revoked_at=datetime.now(UTC) if revoked else None,
    )


def _make_use_case(stored_token: RefreshToken | None) -> RefreshTokenUseCase:
    token_repo = AsyncMock()
    token_repo.get_by_hash.return_value = stored_token

    token_service = MagicMock()
    token_service.decode_refresh_token.return_value = {"type": "refresh"}
    token_service.create_token_pair.return_value = TokenPair(
        access_token="new.access.jwt",
        refresh_token="new.refresh.jwt",
        refresh_jti=uuid.uuid4(),
    )

    return RefreshTokenUseCase(token_repo=token_repo, token_service=token_service)


@pytest.mark.asyncio
async def test_refresh_returns_new_tokens_when_valid():
    use_case = _make_use_case(_make_stored_token())
    result = await use_case.execute(RefreshInputDTO(refresh_token=_RAW_TOKEN))
    assert result.access_token == "new.access.jwt"
    assert result.refresh_token == "new.refresh.jwt"


@pytest.mark.asyncio
async def test_refresh_raises_token_invalid_when_not_found():
    use_case = _make_use_case(stored_token=None)
    with pytest.raises(TokenInvalid):
        await use_case.execute(RefreshInputDTO(refresh_token=_RAW_TOKEN))


@pytest.mark.asyncio
async def test_refresh_raises_token_revoked_when_already_revoked():
    use_case = _make_use_case(_make_stored_token(revoked=True))
    with pytest.raises(TokenRevoked):
        await use_case.execute(RefreshInputDTO(refresh_token=_RAW_TOKEN))


@pytest.mark.asyncio
async def test_refresh_raises_token_expired_when_past_expiry():
    use_case = _make_use_case(_make_stored_token(expired=True))
    with pytest.raises(TokenExpired):
        await use_case.execute(RefreshInputDTO(refresh_token=_RAW_TOKEN))


@pytest.mark.asyncio
async def test_refresh_rotates_token_by_revoking_old_one():
    token_repo = AsyncMock()
    token_repo.get_by_hash.return_value = _make_stored_token()
    token_service = MagicMock()
    token_service.decode_refresh_token.return_value = {"type": "refresh"}
    token_service.create_token_pair.return_value = TokenPair(
        access_token="new.acc", refresh_token="new.ref", refresh_jti=uuid.uuid4()
    )
    use_case = RefreshTokenUseCase(token_repo=token_repo, token_service=token_service)

    await use_case.execute(RefreshInputDTO(refresh_token=_RAW_TOKEN))

    token_repo.revoke.assert_called_once()
    token_repo.save.assert_called_once()
