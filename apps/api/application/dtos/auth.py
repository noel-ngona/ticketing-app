from __future__ import annotations

from dataclasses import dataclass


@dataclass
class LoginInputDTO:
    email: str
    password: str


@dataclass
class LoginOutputDTO:
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


@dataclass
class RefreshInputDTO:
    refresh_token: str


@dataclass
class LogoutInputDTO:
    refresh_token: str
