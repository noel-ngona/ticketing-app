from __future__ import annotations

import hashlib
from datetime import UTC, datetime, timedelta

from application.dtos.auth import LoginOutputDTO, RefreshInputDTO
from application.ports.token_repository import ITokenRepository
from application.ports.token_service import ITokenService
from domain.entities.refresh_token import RefreshToken
from domain.exceptions.auth import TokenExpired, TokenInvalid, TokenRevoked


class RefreshTokenUseCase:
    def __init__(
        self,
        token_repo: ITokenRepository,
        token_service: ITokenService,
        refresh_token_expire_days: int = 30,
    ) -> None:
        self._token_repo = token_repo
        self._token_service = token_service
        self._refresh_token_expire_days = refresh_token_expire_days

    async def execute(self, dto: RefreshInputDTO) -> LoginOutputDTO:
        token_hash = hashlib.sha256(dto.refresh_token.encode()).hexdigest()
        stored = await self._token_repo.get_by_hash(token_hash)

        if stored is None:
            raise TokenInvalid("Refresh token not found.")
        if stored.is_revoked:
            raise TokenRevoked("Refresh token has been revoked.")
        if stored.is_expired:
            raise TokenExpired("Refresh token has expired.")

        # Validates JWT signature and token type; may also raise TokenExpired/TokenInvalid
        self._token_service.decode_refresh_token(dto.refresh_token)

        # Rotate: revoke old token, issue new pair
        await self._token_repo.revoke(token_hash, revoked_at=datetime.now(UTC))

        new_pair = self._token_service.create_token_pair(stored.user_id)
        new_hash = hashlib.sha256(new_pair.refresh_token.encode()).hexdigest()
        new_entity = RefreshToken(
            id=new_pair.refresh_jti,
            user_id=stored.user_id,
            token_hash=new_hash,
            expires_at=datetime.now(UTC) + timedelta(days=self._refresh_token_expire_days),
        )
        await self._token_repo.save(new_entity)

        return LoginOutputDTO(
            access_token=new_pair.access_token,
            refresh_token=new_pair.refresh_token,
        )
