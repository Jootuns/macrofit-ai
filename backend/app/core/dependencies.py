from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.database import get_db
from app.repositories.user_repository import get_user_by_id
from app.repositories.token_repository import is_token_revoked



# Indica a FastAPI que se utilizará autenticación Bearer.
bearer_scheme = HTTPBearer()

def get_current_token_payload(
        credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
        db: Session = Depends(get_db),
):
    # Extrae únicamente el JWT de las credenciales.
    token = credentials.credentials

    # Valida el token y obtiene el ID almacenado en "sub".
    token_data = decode_access_token(token)

#Token mal formado, firma inválida o expirando
    if token_data is None:
        raise HTTPException(
            status_code=401,
            detail="Token inválido o caducado."
        )

#Token válido pero revocado por logout
    if is_token_revoked(db=db, jti=token_data["jti"]):
        raise HTTPException(
            status_code=401,
            detail="Token revocado."
        )
    return token_data


def get_current_user(
    token_data: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):

    user_id = token_data["user_id"]

    # Busca en PostgreSQL al usuario identificado por el JWT.
    user = get_user_by_id(
        db=db,
        user_id=token_data["user_id"],
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario desactivado.",
            )

    return user