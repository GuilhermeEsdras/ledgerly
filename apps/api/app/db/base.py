from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

# Predictable constraint names (pk_accounts, ck_accounts_balance_not_negative, ...), so
# migrations are reviewable and code can tell which constraint a database error came from.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Base class for all ORM models. Alembic reads Base.metadata to autogenerate migrations."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)
    # Read server-generated values (created_at, identity ids) back with INSERT ... RETURNING
    # instead of a second SELECT.
    __mapper_args__ = {"eager_defaults": True}
