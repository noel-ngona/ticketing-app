from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

from jose import ExpiredSignatureError, JWTError, jwt

from application.ports.token_service import ITokenService, TokenPair
from domain.exceptions.auth import TokenExpired, TokenInvalid
from infrastructure.config import settings


class JwtTokenService(ITokenService):
    def create_token_pair(self, user_id: uuid.UUID) -> TokenPair:
        jti = uuid.uuid4()
        now = datetime.now(timezone.utc)

        access_payload = {
            "sub": str(user_id),
            "type": "access",
            "iat": now,
            "exp": now + timedelta(minutes=settings.access_token_expire_minutes),
        }
        refresh_payload = {
            "sub": str(user_id),
            "jti": str(jti),
            "type": "refresh",
            "iat": now,
            "exp": now + timedelta(days=settings.refresh_token_expire_days),
        }

        access_token = jwt.encode(
            access_payload, settings.secret_key, algorithm=settings.algorithm
        )
        refresh_token = jwt.encode(
            refresh_payload, settings.secret_key, algorithm=settings.algorithm
        )

        return TokenPair(
            access_token=access_token,
            refresh_token=refresh_token,
            refresh_jti=jti,
        )

    def decode_refresh_token(self, token: str) -> dict:
        try:
            payload = jwt.decode(
                token, settings.secret_key, algorithms=[settings.algorithm]
            )
        except ExpiredSignatureError as exc:
            raise TokenExpired("Refresh token has expired.") from exc
        except JWTError as exc:
            raise TokenInvalid("Invalid refresh token.") from exc

        if payload.get("type") != "refresh":
            raise TokenInvalid("Token is not a refresh token.")

        return payload
