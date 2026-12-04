from typing import Annotated

from pydantic import Field, StrictInt

# Upper bound for a single operation: R$ 1,000,000.00. Keeps the public demo sane and far
# from any integer limit. StrictInt refuses 10.5 and "10": amounts are whole cents only.
MAX_AMOUNT_CENTS = 100_000_000

AmountCents = Annotated[
    StrictInt,
    Field(gt=0, le=MAX_AMOUNT_CENTS, description="Amount in cents (e.g. 1050 = 10.50)."),
]
