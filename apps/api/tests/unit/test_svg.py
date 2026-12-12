"""Unit tests for pure SVG rendering, normalization, HTTP headers, and probe fallbacks."""

import time
import xml.etree.ElementTree as ET
from contextlib import contextmanager

import pytest
from fastapi.testclient import TestClient

from app.interfaces.http.app import build_api
from app.interfaces.http.svg import (
    Lang,
    SystemSnapshot,
    Theme,
    normalize_lang,
    normalize_theme,
    render_cover_svg,
    render_invariants_badge_svg,
    render_status_badge_svg,
)
from app.settings import Settings

EXPECTED_CACHE_CONTROL = "public, max-age=30, s-maxage=30, stale-while-revalidate=60"


def _assert_valid_pure_svg(svg: str) -> ET.Element:
    assert "<script" not in svg.lower()
    assert "@keyframes" in svg
    root = ET.fromstring(svg)
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    return root


class _HealthySession:
    def execute(self, _statement: object) -> int:
        return 1


class _FailingSession:
    def execute(self, _statement: object) -> None:
        raise RuntimeError("database unreachable")


class _SlowSession:
    def __init__(self, delay_seconds: float) -> None:
        self._delay = delay_seconds

    def execute(self, _statement: object) -> int:
        time.sleep(self._delay)
        return 1


def _make_factory(session: object):
    @contextmanager
    def _factory():
        yield session

    return _factory


def test_normalize_theme_and_lang() -> None:
    assert normalize_theme(None) == "dark"
    assert normalize_theme("LIGHT") == "light"
    assert normalize_theme("invalid") == "dark"

    assert normalize_lang(None) == "en"
    assert normalize_lang("pt-BR") == "pt-BR"
    assert normalize_lang("pt_br") == "pt-BR"
    assert normalize_lang("es-AR") == "es"
    assert normalize_lang("fr") == "en"


@pytest.mark.parametrize("theme", ["dark", "light"])
@pytest.mark.parametrize(
    ("lang", "expected_snippet"),
    [
        ("en", "Every cent accounted for,"),
        ("pt-BR", "Cada centavo no lugar,"),
        ("es", "Cada centavo en su lugar,"),
    ],
)
def test_render_cover_svg_supports_themes_and_languages(
    theme: Theme, lang: Lang, expected_snippet: str
) -> None:
    snapshot = SystemSnapshot(
        api_ok=True,
        db_ok=True,
        db_state="reachable",
        latency_ms=14,
        api_version="0.3.0",
    )
    svg = render_cover_svg(snapshot, theme=theme, lang=lang)
    root = _assert_valid_pure_svg(svg)
    assert root.attrib["viewBox"] == "0 0 1200 420"
    assert root.attrib["width"] == "1200"
    assert root.attrib["height"] == "420"
    assert expected_snippet in svg
    assert "14ms" in svg
    expected_bg = "#07080d" if theme == "dark" else "#f8fafc"
    assert expected_bg in svg


@pytest.mark.parametrize("theme", ["dark", "light"])
@pytest.mark.parametrize("lang", ["en", "pt-BR", "es"])
def test_render_badges_produce_valid_pure_svg(theme: Theme, lang: Lang) -> None:
    snapshot = SystemSnapshot(
        api_ok=True,
        db_ok=True,
        db_state="reachable",
        latency_ms=8,
        api_version="0.3.0",
    )
    for rendered in (
        render_status_badge_svg(snapshot, theme=theme, lang=lang),
        render_invariants_badge_svg(snapshot, theme=theme, lang=lang),
    ):
        _assert_valid_pure_svg(rendered)


@pytest.mark.parametrize("path", ["/svg/cover", "/svg/badge/status", "/svg/badge/invariants"])
def test_svg_routes_set_required_headers_and_stay_out_of_openapi(path: str) -> None:
    api = build_api(Settings(_env_file=None), _make_factory(_HealthySession()))
    client = TestClient(api)

    response = client.get(path, params={"theme": "light", "lang": "pt-BR"})

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/svg+xml; charset=utf-8"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["cache-control"] == EXPECTED_CACHE_CONTROL
    _assert_valid_pure_svg(response.text)
    assert path not in api.openapi()["paths"]


def test_svg_routes_fallback_gracefully_when_db_fails() -> None:
    api = build_api(Settings(_env_file=None), _make_factory(_FailingSession()))
    client = TestClient(api)

    cover = client.get("/svg/cover", params={"lang": "en"})
    badge = client.get("/svg/badge/status", params={"lang": "en"})

    assert cover.status_code == 200
    assert badge.status_code == 200
    _assert_valid_pure_svg(cover.text)
    _assert_valid_pure_svg(badge.text)
    assert "degraded" in cover.text
    assert "degraded" in badge.text


def test_svg_routes_fallback_gracefully_when_db_times_out() -> None:
    settings = Settings(_env_file=None, svg_probe_timeout_seconds=0.05)
    api = build_api(settings, _make_factory(_SlowSession(delay_seconds=0.4)))
    client = TestClient(api)

    started = time.perf_counter()
    cover = client.get("/svg/cover", params={"lang": "pt-BR"})
    elapsed = time.perf_counter() - started

    assert cover.status_code == 200
    assert elapsed < 0.35
    _assert_valid_pure_svg(cover.text)
    assert "aquecendo" in cover.text
