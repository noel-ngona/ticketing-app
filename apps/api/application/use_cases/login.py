from __future__ import annotations

import hashlib
from datetime import UTC, datetime, timedelta

from application.dtos.auth import LoginInputDTO, LoginOutputDTO
from application.ports.password_hasher import IPasswordHasher
from application.ports.token_repository import ITokenRepository
from application.ports.token_service import ITokenService
from application.ports.user_repository import IUserRepository
from domain.entities.refresh_token import RefreshToken
from domain.exceptions.auth import InactiveUser, InvalidCredentials


class LoginUseCase:
    def __init__(
        self,
        user_repo: IUserRepository,
        token_repo: ITokenRepository,
        password_hasher: IPasswordHasher,
        token_service: ITokenService,
        refresh_token_expire_days: int = 30,
    ) -> None:
        self._user_repo = user_repo
        self._token_repo = token_repo
        self._password_hasher = password_hasher
        self._token_service = token_service
        self._refresh_token_expire_days = refresh_token_expire_days

    async def execute(self, dto: LoginInputDTO) -> LoginOutputDTO:
        user = await self._user_repo.get_by_email(dto.email.lower())
        if user is None or not self._password_hasher.verify(dto.password, user.hashed_password):
            raise InvalidCredentials("Invalid email or password.")

        if not user.is_active:
            raise InactiveUser("User account is inactive.")

        token_pair = self._token_service.create_token_pair(user.id)

        token_hash = hashlib.sha256(token_pair.refresh_token.encode()).hexdigest()
        refresh_entity = RefreshToken(
            id=token_pair.refresh_jti,
            user_id=user.id,
            token_hash=token_hash,
            expires_at=datetime.now(UTC) + timedelta(days=self._refresh_token_expire_days),
        )
        await self._token_repo.save(refresh_entity)

        return LoginOutputDTO(
            access_token=token_pair.access_token,
            refresh_token=token_pair.refresh_token,
        )
