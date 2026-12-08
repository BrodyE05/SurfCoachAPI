# models.py
# One class per table. This describes what is stored, nothing else.

import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class User(Base):
    __tablename__ = "users"

    # Random UUID, generated automatically. Hard to guess
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    # looking up by email (login) fast.
    email: Mapped[str] = mapped_column(String, unique=True, index=True)

    # Never the raw password, only the argon2 hash
    hashed_password: Mapped[str] = mapped_column(String)

    # Set by the database itself at insert time.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )