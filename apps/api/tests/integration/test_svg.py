"""Integration tests for dynamic SVG endpoints against a real PostgreSQL instance."""

import xml.etree.ElementTree as ET

import pytest
from fastapi.testclient import TestClient

EXPECTED_CACHE_CONTROL = "public, max-age=30, s-maxage=30, stale-while-revalidate=60"


@pytest.mark.parametrize("theme", ["dark", "light"])
@pytest.mark.parametrize(
    ("lang", "expected_text"),
    [
        ("en", "Every cent accounted for,"),
        ("pt-BR", "Cada centavo no lugar,"),
        ("es", "Cada centavo en su lugar,"),
    ],
)
def test_svg_cover_live_against_postgres(
    client: TestClient, theme: str, lang: str, expected_text: str
) -> None:
    response = client.get("/svg/cover", params={"theme": theme, "lang": lang})

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/svg+xml; charset=utf-8"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["cache-control"] == EXPECTED_CACHE_CONTROL
    assert "<script" not in response.text.lower()
    assert expected_text in response.text
    root = ET.fromstring(response.text)
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    assert root.attrib["viewBox"] == "0 0 1200 420"
    assert root.attrib["width"] == "1200"
    assert root.attrib["height"] == "420"


@pytest.mark.parametrize("path", ["/svg/badge/status", "/svg/badge/invariants"])
def test_svg_badges_live_against_postgres(client: TestClient, path: str) -> None:
    response = client.get(path, params={"theme": "dark", "lang": "en"})

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/svg+xml; charset=utf-8"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["cache-control"] == EXPECTED_CACHE_CONTROL
    assert "<script" not in response.text.lower()
    root = ET.fromstring(response.text)
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    assert root.attrib["height"] == "20"
