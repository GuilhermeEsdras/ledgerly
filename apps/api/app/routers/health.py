from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_session

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
def health() -> dict[str, str]:
    """Liveness: the app is up. Does not touch the database."""
    return {"status": "ok"}


@router.get("/db")
def health_db(session: Annotated[Session, Depends(get_session)]) -> dict[str, str]:
    """Readiness: the app can reach the database."""
    session.execute(text("SELECT 1"))
    return {"status": "ok", "database": "reachable"}
