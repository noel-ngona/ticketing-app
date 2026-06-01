class AuthError(Exception):
    """Base authentication error."""


class InvalidCredentials(AuthError):
    """Raised when email/password do not match."""


class UserNotFound(AuthError):
    """Raised when a user cannot be found."""


class InactiveUser(AuthError):
    """Raised when the user account is inactive."""


class TokenExpired(AuthError):
    """Raised when a JWT has expired."""


class TokenRevoked(AuthError):
    """Raised when a refresh token has been revoked."""


class TokenInvalid(AuthError):
    """Raised when a JWT is malformed or otherwise invalid."""
