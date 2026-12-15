# models.py
# One class per table. This describes what is stored, nothing else.
#This is also used so the python can use queries to the database.

import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Uuid, func

from .database import Base


class User(Base):
    __tablename__ = "users"

    # Random UUID, generated automatically. Hard to guess
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    # looking up by email (login) fast.
    email: Mapped[str] = mapped_column(String, unique=True, index=True)

    # Never the raw password, only the argon2 hash
    hashed_password: Mapped[str] = mapped_column(String)

    # The user's name, for display purposes.
    name: Mapped[str] = mapped_column(String(50))

    # Set by the database itself at insert time.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

class Profile(Base):
    __tablename__ = "profiles"

    # One profile per user: the user's id is also this table's primary key.
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    height_cm: Mapped[int] = mapped_column(Integer)
    weight_kg: Mapped[float] = mapped_column(Float)
    skill: Mapped[str] = mapped_column(String(20))
    region: Mapped[str] = mapped_column(String(100))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )