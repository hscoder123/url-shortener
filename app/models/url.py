import uuid
from datetime import datetime

from sqlalchemy import String, DateTime, func, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class URL(Base):
    __tablename__ = "urls"
    __table_args__ = {"schema": "app"}

    # Internal ID
    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )
    long_url: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    short_url: Mapped[str] = mapped_column(
        String(10),
        unique=True,
        index=True,
        nullable=False
    )
    alias: Mapped[str | None] = mapped_column(String(50), unique=True, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )