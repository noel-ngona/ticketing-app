from __future__ import annotations

import re

_EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")


class Email:
    def __init__(self, value: str) -> None:
        if not _EMAIL_REGEX.match(value):
            raise ValueError(f"Invalid email address: {value!r}")
        self._value = value.lower()

    @property
    def value(self) -> str:
        return self._value

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Email):
            return self._value == other._value
        return NotImplemented

    def __hash__(self) -> int:
        return hash(self._value)

    def __repr__(self) -> str:
        return f"Email({self._value!r})"
