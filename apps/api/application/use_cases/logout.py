from __future__ import annotations

import hashlib
from datetime import UTC, datetime

from application.dtos.auth import LogoutInputDTO
from application.ports.token_repository import ITokenRepository
from domain.exceptions.auth import TokenInvalid, TokenRevoked


class LogoutUseCase:
    def __init__(self, token_repo: ITokenRepository) -> None:
        self._token_repo = token_repo

    async def execute(self, dto: LogoutInputDTO) -> None:
        token_hash = hashlib.sha256(dto.refresh_token.encode()).hexdigest()
        stored = await self._token_repo.get_by_hash(token_hash)

        if stored is None:
            raise TokenInvalid("Refresh token not found.")
        if stored.is_revoked:
            raise TokenRevoked("Refresh token already revoked.")

        await self._token_repo.revoke(token_hash, revoked_at=datetime.now(UTC))
