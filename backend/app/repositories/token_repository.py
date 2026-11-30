from sqlalchemy.orm import Session
from datetime import datetime

from app.models import RevokedToken


def is_token_revoked(
        db: Session,
        jti: str,
) -> bool:
    token = (
        db.query(RevokedToken)
        .filter(RevokedToken.jti == jti)
        .first()
    )
    return token is not None
    

def revoke_token(
        db: Session,
        jti: str,
        expires_at: datetime
) -> RevokedToken: 
    existing = (
        db.query(RevokedToken)
        .filter(RevokedToken.jti == jti)
        .first()
    )
    if existing is not None:
        return existing

    revoked = RevokedToken(jti=jti, expires_at=expires_at)
    db.add(revoked)
    db.commit()
    db.refresh(revoked)
    return revoked


