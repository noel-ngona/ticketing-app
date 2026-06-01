import uuid

import pytest

from domain.entities.user import User
from domain.value_objects.email import Email


def test_user_is_active_by_default():
    user = User(
        id=uuid.uuid4(),
        email="test@example.com",
        hashed_password="hashed",
        full_name="Test User",
    )
    assert user.is_active is True


def test_user_can_be_created_inactive():
    user = User(
        id=uuid.uuid4(),
        email="inactive@example.com",
        hashed_password="hashed",
        full_name="Inactive User",
        is_active=False,
    )
    assert user.is_active is False


def test_email_rejects_invalid_format():
    with pytest.raises(ValueError):
        Email("not-an-email")


def test_email_normalises_to_lowercase():
    email = Email("TEST@Example.COM")
    assert email.value == "test@example.com"


def test_emails_are_equal_when_same_address():
    assert Email("a@b.com") == Email("A@B.COM")


def test_email_rejects_missing_tld():
    with pytest.raises(ValueError):
        Email("user@domain")
