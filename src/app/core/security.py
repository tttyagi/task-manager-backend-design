
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

from jose import jwt,JWTError
from pwdlib import PasswordHash

from app.core.config import settings



# Password hashing


password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)



# RSA key loading

PRIVATE_KEY = Path(settings.JWT_PRIVATE_KEY_PATH).read_text()
PUBLIC_KEY = Path(settings.JWT_PUBLIC_KEY_PATH).read_text()



# JWT access token generation


def create_access_token(user_id: int, email: str, role: str) -> str:
    now = datetime.now(timezone.utc)

    expire = now + timedelta(
        minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "token_type": "access",
        "sub": str(user_id),
        "email": email,
        "role": role,
        "iat": now,
        "exp": expire,
        "iss": settings.JWT_ISSUER,
        "aud": settings.JWT_AUDIENCE,
        "jti": str(uuid4()),
    }

    token = jwt.encode(
        payload,
        PRIVATE_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

    return token

def create_refresh_token(user_id: int, email: str, role: str) -> str:
    now = datetime.now(timezone.utc)

    expire = now + timedelta(
        days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS
    )

    payload = {
        "sub": str(user_id),
        "email": email,
        "role": role,
        "token_type": "refresh",
        "iat": now,
        "exp": expire,
        "iss": settings.JWT_ISSUER,
        "aud": settings.JWT_AUDIENCE,
        "jti": str(uuid4()),
    }

    token = jwt.encode(
        payload,
        PRIVATE_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

    return token

# JWT access token verification


def verify_access_token(token: str) -> dict:
    payload = jwt.decode(
        token,
        PUBLIC_KEY,
        algorithms=[settings.JWT_ALGORITHM],
        issuer=settings.JWT_ISSUER,
        audience=settings.JWT_AUDIENCE,
    )

    if payload.get("token_type") != "access":
        raise JWTError("Invalid token type")

    return payload

def verify_refresh_token(token: str) -> dict:
    payload = jwt.decode(
        token,
        PUBLIC_KEY,
        algorithms=[settings.JWT_ALGORITHM],
        issuer=settings.JWT_ISSUER,
        audience=settings.JWT_AUDIENCE,
    )

    if payload.get("token_type") != "refresh":
        raise JWTError("Invalid token type")

    return payload