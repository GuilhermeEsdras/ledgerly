"""Dynamic SVG endpoints for the README cover and live status badges.

Hidden from the OpenAPI schema (include_in_schema=False) so frontend contract generation
stays focused on wallet JSON endpoints.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response

from app.infrastructure.db.probe import probe_database
from app.interfaces.http.svg import (
    SystemSnapshot,
    normalize_lang,
    normalize_theme,
    render_cover_svg,
    render_invariants_badge_svg,
    render_status_badge_svg,
)

SVG_MEDIA_TYPE = "image/svg+xml; charset=utf-8"
SVG_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Cache-Control": "public, max-age=30, s-maxage=30, stale-while-revalidate=60",
}

router = APIRouter(prefix="/svg", include_in_schema=False)


def get_system_snapshot(request: Request) -> SystemSnapshot:
    """Probe PostgreSQL availability with a short timeout and graceful fallback."""
    settings = request.app.state.settings
    probe = probe_database(
        request.app.state.session_factory,
        timeout_seconds=settings.svg_probe_timeout_seconds,
    )
    return SystemSnapshot(
        api_ok=True,
        db_ok=probe.ok,
        db_state=probe.state,
        latency_ms=probe.latency_ms,
        api_version=request.app.version,
    )


SnapshotDep = Annotated[SystemSnapshot, Depends(get_system_snapshot)]


def _svg_response(content: str) -> Response:
    return Response(content=content, media_type=SVG_MEDIA_TYPE, headers=SVG_HEADERS)


@router.get("/cover")
def svg_cover(
    snapshot: SnapshotDep,
    theme: str | None = None,
    lang: str | None = None,
) -> Response:
    """Render the animated SVG cover banner reflecting live API and database status."""
    svg = render_cover_svg(
        snapshot,
        theme=normalize_theme(theme),
        lang=normalize_lang(lang),
    )
    return _svg_response(svg)


@router.get("/badge/status")
def svg_status_badge(
    snapshot: SnapshotDep,
    theme: str | None = None,
    lang: str | None = None,
) -> Response:
    """Render a compact live status badge for API + PostgreSQL."""
    svg = render_status_badge_svg(
        snapshot,
        theme=normalize_theme(theme),
        lang=normalize_lang(lang),
    )
    return _svg_response(svg)


@router.get("/badge/invariants")
def svg_invariants_badge(
    snapshot: SnapshotDep,
    theme: str | None = None,
    lang: str | None = None,
) -> Response:
    """Render a compact badge highlighting Ledgerly's core invariants."""
    svg = render_invariants_badge_svg(
        snapshot,
        theme=normalize_theme(theme),
        lang=normalize_lang(lang),
    )
    return _svg_response(svg)
