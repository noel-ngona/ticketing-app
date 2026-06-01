from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from application.use_cases.login import LoginUseCase
from application.use_cases.logout import LogoutUseCase
from application.use_cases.refresh_token import RefreshTokenUseCase
from infrastructure.adapters.bcrypt_password_hasher import BcryptPasswordHasher
from infrastructure.adapters.jwt_token_service import JwtTokenService
from infrastructure.config import settings
from infrastructure.database import get_db_session
from infrastructure.repositories.postgres_token_repository import PostgresTokenRepository
from infrastructure.repositories.postgres_user_repository import PostgresUserRepository

# Stateless singletons — instantiated once at startup
_password_hasher = BcryptPasswordHasher()
_token_service = JwtTokenService()

DbSession = Annotated[AsyncSession, Depends(get_db_session)]


def get_user_repo(session: DbSession) -> PostgresUserRepository:
    return PostgresUserRepository(session)


def get_token_repo(session: DbSession) -> PostgresTokenRepository:
    return PostgresTokenRepository(session)


def get_login_use_case(
    user_repo: Annotated[PostgresUserRepository, Depends(get_user_repo)],
    token_repo: Annotated[PostgresTokenRepository, Depends(get_token_repo)],
) -> LoginUseCase:
    return LoginUseCase(
        user_repo=user_repo,
        token_repo=token_repo,
        password_hasher=_password_hasher,
        token_service=_token_service,
        refresh_token_expire_days=settings.refresh_token_expire_days,
    )


def get_refresh_token_use_case(
    token_repo: Annotated[PostgresTokenRepository, Depends(get_token_repo)],
) -> RefreshTokenUseCase:
    return RefreshTokenUseCase(
        token_repo=token_repo,
        token_service=_token_service,
        refresh_token_expire_days=settings.refresh_token_expire_days,
    )


def get_logout_use_case(
    token_repo: Annotated[PostgresTokenRepository, Depends(get_token_repo)],
) -> LogoutUseCase:
    return LogoutUseCase(token_repo=token_repo)
