import uuid
from dataclasses import dataclass

from app.application.ports import UnitOfWork
from app.domain.transaction import Transaction


@dataclass(frozen=True, slots=True)
class StatementPage:
    items: list[Transaction]
    # Pass as `before` to get the next (older) page; None when there is nothing older.
    next_cursor: int | None


@dataclass(frozen=True, slots=True)
class ListStatement:
    """Newest first, with keyset pagination: `before` is the last id of the previous page.

    Unlike OFFSET, the cost doesn't grow with the page number, and a transaction arriving
    between two requests doesn't push items into the wrong page.
    """

    uow: UnitOfWork

    def __call__(
        self, account_id: uuid.UUID, *, limit: int = 20, before: int | None = None
    ) -> StatementPage:
        self.uow.accounts.get(account_id)  # 404 for an unknown account, not an empty page
        # Ask for one extra row: if it comes back, there is an older page.
        rows = self.uow.transactions.list_page(account_id, limit=limit + 1, before=before)
        page = rows[:limit]
        next_cursor = page[-1].id if len(rows) > limit else None
        return StatementPage(items=page, next_cursor=next_cursor)
