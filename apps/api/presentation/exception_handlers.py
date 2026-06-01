from fastapi import Request
from fastapi.responses import JSONResponse

from domain.exceptions.auth import (
    InactiveUser,
    InvalidCredentials,
    TokenExpired,
    TokenInvalid,
    TokenRevoked,
    UserNotFound,
)


async def _unauthorized(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=401, content={"detail": str(exc)})


async def _forbidden(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=403, content={"detail": str(exc)})


# UserNotFound maps to 401 (same as InvalidCredentials) to avoid user enumeration
EXCEPTION_HANDLERS: dict = {
    InvalidCredentials: _unauthorized,
    UserNotFound: _unauthorized,
    TokenRevoked: _unauthorized,
    TokenExpired: _unauthorized,
    TokenInvalid: _unauthorized,
    InactiveUser: _forbidden,
}
