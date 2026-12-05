"""Money as integer cents (docs/en/DECISIONS.md #1).

Floats can't represent 0.10 exactly; 0.1 + 0.2 != 0.3. Whole cents in an int (and BIGINT in
Postgres) add and subtract exactly, so a balance never drifts by a fraction of a cent.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.domain.errors import InvalidAmount

# Upper bound for a single operation: 1,000,000.00 USD. Keeps the public demo sane and far from
# any integer limit. The HTTP schema and the front end derive their limits from this constant.
MAX_OPERATION_CENTS = 100_000_000


@dataclass(frozen=True, slots=True, order=True)
class Money:
    """A non-negative amount of US dollar cents. Immutable: arithmetic returns a new value."""

    cents: int

    def __post_init__(self) -> None:
        # bool is a subclass of int; True must not be accepted as one cent.
        if type(self.cents) is not int:
            raise InvalidAmount(f"Money needs whole cents, got {self.cents!r}.")
        if self.cents < 0:
            raise InvalidAmount("Money can't be negative.")

    @classmethod
    def zero(cls) -> Money:
        return cls(0)

    @classmethod
    def amount(cls, cents: int) -> Money:
        """An amount for one operation: more than zero and at most MAX_OPERATION_CENTS."""
        money = cls(cents)
        if not 0 < money.cents <= MAX_OPERATION_CENTS:
            raise InvalidAmount(
                f"Amount must be between 1 and {MAX_OPERATION_CENTS} cents, got {cents}."
            )
        return money

    def __add__(self, other: Money) -> Money:
        return Money(self.cents + other.cents)

    def __sub__(self, other: Money) -> Money:
        # A negative result raises in __post_init__: callers check funds first.
        return Money(self.cents - other.cents)
