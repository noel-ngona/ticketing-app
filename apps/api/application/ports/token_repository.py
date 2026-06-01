from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime

from domain.entities.refresh_token import RefreshToken


class ITokenRepository(ABC):
    @abstractmethod
    async def save(self, token: RefreshToken) -> None: ...

    @abstractmethod
    async def get_by_hash(self, token_hash: str) -> RefreshToken | None: ...

    @abstractmethod
    async def revoke(self, token_hash: str, revoked_at: datetime) -> None: ...
