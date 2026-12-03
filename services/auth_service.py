from passlib.hash import argon2
from datetime import datetime, timedelta, timezone
from backend.config import settings
import jwt

def hash_password(password: str) -> str:
    return argon2.hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    return argon2.verify(password, password_hash)

def create_access_token(user_id: str):
    current_time = datetime.now(timezone.utc)
    expire_time = current_time + timedelta(minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    payload = {
        "sub": user_id,
        "iat": current_time,
        "exp": expire_time
    }

    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return token

def verify_access_token(token: str):
    try:
        decoded_payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        return decoded_payload

    except jwt.ExpiredSignatureError:
        return None

    except jwt.InvalidTokenError:
        return None