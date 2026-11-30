
from datetime import datetime, timezone

from sqlalchemy import  DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column


from app.db.base import Base


class RevokedToken(Base):

    __tablename__ = "revoked_tokens"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    jti: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
        unique=True,
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
    )

    revoked_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    

