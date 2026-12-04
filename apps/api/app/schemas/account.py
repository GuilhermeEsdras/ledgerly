import uuid
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

OwnerName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]


class AccountCreate(BaseModel):
    owner_name: OwnerName


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    owner_name: str
    balance_cents: int
    created_at: datetime


class AccountSummary(BaseModel):
    """What a sender may see about the destination of a transfer: no balance."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    owner_name: str
