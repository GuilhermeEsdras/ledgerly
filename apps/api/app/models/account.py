import uuid
from datetime import datetime

from sqlalchemy import BigInteger, CheckConstraint, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Account(Base):
    __tablename__ = "accounts"
    # Last line of defense: even if a code path forgets the balance check, the database
    # refuses a negative balance (see docs/DECISIONS.md #2).
    __table_args__ = (CheckConstraint("balance_cents >= 0", name="balance_not_negative"),)

    # Random UUIDs: account ids are shared in links and can't be guessed or enumerated.
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    owner_name: Mapped[str] = mapped_column(String(60))
    balance_cents: Mapped[int] = mapped_column(BigInteger, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
