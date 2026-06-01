import hashlib
import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock

import pytest

from application.dtos.auth import LogoutInputDTO
from application.use_cases.logout import LogoutUseCase
from domain.entities.refresh_token import RefreshToken
from domain.exceptions.auth import TokenInvalid, TokenRevoked

_RAW_TOKEN = "some.refresh.token"
_TOKEN_HASH = hashlib.sha256(_RAW_TOKEN.encode()).hexdigest()


def _make_stored_token(revoked: bool = False) -> RefreshToken:
    return RefreshToken(
        id=uuid.uuid4(),
        user_id=uuid.uuid4(),
        token_hash=_TOKEN_HASH,
        expires_at=datetime.now(UTC) + timedelta(days=30),
        revoked_at=datetime.now(UTC) if revoked else None,
    )


@pytest.mark.asyncio
async def test_logout_revokes_token_when_valid():
    token_repo = AsyncMock()
    token_repo.get_by_hash.return_value = _make_stored_token()
    use_case = LogoutUseCase(token_repo=token_repo)

    await use_case.execute(LogoutInputDTO(refresh_token=_RAW_TOKEN))

    token_repo.revoke.assert_called_once()


@pytest.mark.asyncio
async def test_logout_raises_token_invalid_when_not_found():
    token_repo = AsyncMock()
    token_repo.get_by_hash.return_value = None
    use_case = LogoutUseCase(token_repo=token_repo)

    with pytest.raises(TokenInvalid):
        await use_case.execute(LogoutInputDTO(refresh_token=_RAW_TOKEN))


@pytest.mark.asyncio
async def test_logout_raises_token_revoked_when_already_revoked():
    token_repo = AsyncMock()
    token_repo.get_by_hash.return_value = _make_stored_token(revoked=True)
    use_case = LogoutUseCase(token_repo=token_repo)

    with pytest.raises(TokenRevoked):
        await use_case.execute(LogoutInputDTO(refresh_token=_RAW_TOKEN))
