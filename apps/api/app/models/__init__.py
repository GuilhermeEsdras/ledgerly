"""ORM models.

Import every model here so Alembic sees it when autogenerating migrations.

Next step (see docs/ROADMAP.md):
- Account: id, owner_name, balance_cents (int, >= 0), created_at
- Transaction: id, account_id, type (deposit / withdrawal / transfer_in / transfer_out),
  amount_cents (int, > 0), idempotency_key (unique per account), created_at
"""

from app.db.base import Base

__all__ = ["Base"]
