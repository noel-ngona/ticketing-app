from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class TokenPair:
    access_token: str
    refresh_token: str
    refresh_jti: uuid.UUID


class ITokenService(ABC):
    @abstractmethod
    def create_token_pair(self, user_id: uuid.UUID) -> TokenPair: ...

    @abstractmethod
    def decode_refresh_token(self, token: str) -> dict: ...
