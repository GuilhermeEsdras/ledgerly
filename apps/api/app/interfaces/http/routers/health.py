from fastapi import APIRouter
from sqlalchemy import text

from app.interfaces.http.deps import SessionDep
from app.interfaces.http.schemas import HealthOut

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model_exclude_none=True)
def health() -> HealthOut:
    """Liveness: the app is up. Does not touch the database."""
    return HealthOut(status="ok")


@router.get("/db", response_model_exclude_none=True)
def health_db(session: SessionDep) -> HealthOut:
    """Readiness: the app can reach the database."""
    session.execute(text("SELECT 1"))
    return HealthOut(status="ok", database="reachable")
