from datetime import datetime, timedelta, timezone

import jwt
import uuid
from pwdlib import PasswordHash

from app.db.database import settings

password_hasher = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    return password_hasher.verify(
        plain_password,
        hashed_password,
    )


def create_access_token(user_id: int) -> str:
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.jwt_expire_minutes
    )

    payload = {
        "sub": str(user_id),
        "exp": expires_at,
        #To know what token to revokes
        "jti": str(uuid.uuid4()) # Each new token will have a unique id.
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> dict | None:
    try:
        # Verifica la firma y la expiración.
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )

        # Extrae el identificador guardado en "sub".
        user_id = payload.get("sub")
        jti = payload.get("jti")
        exp = payload.get("exp")

        if user_id is None or jti is None or exp is None: 
            return None

        exp_datetime = datetime.fromtimestamp(exp, tz=timezone.utc)

        return {
            "user_id": int(user_id),
            "jti": jti,
            "exp": exp_datetime,
        }   

    except (jwt.InvalidTokenError, ValueError, TypeError):
        return None


