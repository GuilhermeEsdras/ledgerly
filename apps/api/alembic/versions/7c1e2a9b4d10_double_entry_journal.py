"""double-entry journal: entries, postings and a balanced-entry check

Revision ID: 7c1e2a9b4d10
Revises: d0b3373eee64
Create Date: 2026-12-08 10:00:00

Existing statement lines are replayed into the journal, so every balance keeps matching the
sum of its postings (docs/en/DECISIONS.md #14).
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "7c1e2a9b4d10"
down_revision: str | Sequence[str] | None = "d0b3373eee64"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

ENTRY_KIND = postgresql.ENUM("deposit", "withdrawal", "transfer", name="entry_kind")

BACKFILL = """
-- Deposits and withdrawals: one entry per line, against the outside world (NULL account).
INSERT INTO journal_entries (id, kind, created_at)
SELECT md5('line:' || id)::uuid, type::text::entry_kind, created_at
FROM transactions WHERE transfer_id IS NULL;

INSERT INTO postings (entry_id, account_id, amount_cents)
SELECT md5('line:' || id)::uuid, account_id,
       CASE type WHEN 'deposit' THEN amount_cents ELSE -amount_cents END
FROM transactions WHERE transfer_id IS NULL
UNION ALL
SELECT md5('line:' || id)::uuid, NULL,
       CASE type WHEN 'deposit' THEN -amount_cents ELSE amount_cents END
FROM transactions WHERE transfer_id IS NULL;

-- Transfers: one entry per transfer_id, one posting per statement line.
INSERT INTO journal_entries (id, kind, created_at)
SELECT transfer_id, 'transfer', min(created_at)
FROM transactions WHERE transfer_id IS NOT NULL GROUP BY transfer_id;

INSERT INTO postings (entry_id, account_id, amount_cents)
SELECT transfer_id, account_id,
       CASE type WHEN 'transfer_in' THEN amount_cents ELSE -amount_cents END
FROM transactions WHERE transfer_id IS NOT NULL;
"""

# Checked at COMMIT, not per row: an entry is unbalanced between its first and last posting.
BALANCED_TRIGGER = """
CREATE FUNCTION check_entry_balanced() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
  entry uuid := COALESCE(NEW.entry_id, OLD.entry_id);
  total bigint;
BEGIN
  SELECT COALESCE(sum(amount_cents), 0) INTO total FROM postings WHERE entry_id = entry;
  IF total <> 0 THEN
    RAISE EXCEPTION 'journal entry % is unbalanced by % cents', entry, total
      USING ERRCODE = 'check_violation';
  END IF;
  RETURN NULL;
END $$;

CREATE CONSTRAINT TRIGGER postings_balanced
AFTER INSERT OR UPDATE OR DELETE ON postings
DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION check_entry_balanced();
"""


def upgrade() -> None:
    op.create_table(
        "journal_entries",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("kind", ENTRY_KIND, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_journal_entries")),
    )
    op.create_table(
        "postings",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("entry_id", sa.Uuid(), nullable=False),
        sa.Column("account_id", sa.Uuid(), nullable=True),
        sa.Column("amount_cents", sa.BigInteger(), nullable=False),
        sa.CheckConstraint("amount_cents <> 0", name=op.f("ck_postings_amount_not_zero")),
        sa.ForeignKeyConstraint(
            ["account_id"], ["accounts.id"], name=op.f("fk_postings_account_id_accounts")
        ),
        sa.ForeignKeyConstraint(
            ["entry_id"],
            ["journal_entries.id"],
            name=op.f("fk_postings_entry_id_journal_entries"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_postings")),
    )
    op.create_index("ix_postings_account_id", "postings", ["account_id"])
    op.create_index("ix_postings_entry_id", "postings", ["entry_id"])
    op.execute(BACKFILL)
    op.execute(BALANCED_TRIGGER)


def downgrade() -> None:
    op.execute("DROP TRIGGER postings_balanced ON postings")
    op.execute("DROP FUNCTION check_entry_balanced()")
    op.drop_table("postings")
    op.drop_table("journal_entries")
    ENTRY_KIND.drop(op.get_bind())
