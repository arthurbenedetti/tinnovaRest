import pytest


@pytest.fixture
def admin_payload():
    return {
        "sub": "user-123",
        "realm_access": {"roles": ["admin", "user"]},
        "preferred_username": "admin_user"
    }

@pytest.fixture
def regular_user_payload():
    return {
        "sub": "user-456",
        "realm_access": {"roles": ["user"]},
        "preferred_username": "common_user"
    }