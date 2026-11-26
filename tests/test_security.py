from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    verify_access_token,
    create_refresh_token,
    verify_refresh_token,
)


# Test 1: Password hashing
def test_hash_password():
    password = "my_secure_password"

    hashed_password = hash_password(password)

    assert hashed_password != password


# Test 2: Correct password verification
def test_verify_correct_password():
    password = "my_secure_password"
    hashed_password = hash_password(password)

    assert verify_password(password, hashed_password) is True


# Test 3: Incorrect password verification
def test_verify_wrong_password():
    password = "my_secure_password"
    hashed_password = hash_password(password)

    assert verify_password("wrong_password", hashed_password) is False


# Test 4: Access token generation and verification
def test_access_token():
    token = create_access_token(
        user_id=1,
        email="test@example.com",
        role="USER",
    )

    payload = verify_access_token(token)

    assert payload["sub"] == "1"
    assert payload["email"] == "test@example.com"
    assert payload["role"] == "USER"
    assert payload["token_type"] == "access"


# Test 5: Refresh token generation and verification
def test_refresh_token():
    token = create_refresh_token(
        user_id=1,
        email="test@example.com",
        role="USER",
    )

    payload = verify_refresh_token(token)

    assert payload["sub"] == "1"
    assert payload["email"] == "test@example.com"
    assert payload["role"] == "USER"
    assert payload["token_type"] == "refresh"