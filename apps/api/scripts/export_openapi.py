"""Write the API's OpenAPI schema to a file, so the front end can generate types from it
without a running server (locally or in CI).

Usage: uv run python -m scripts.export_openapi [output_path]
"""

import json
import sys
from pathlib import Path

from app.infrastructure.db.engine import build_engine, build_session_factory
from app.interfaces.http.app import build_api
from app.settings import Settings

DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "openapi.json"


def main() -> None:
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUTPUT
    # Default settings, not the local .env: the schema must not depend on who exports it.
    settings = Settings(_env_file=None)
    api = build_api(settings, build_session_factory(build_engine(settings)))
    output.write_text(json.dumps(api.openapi(), indent=2) + "\n")
    print(f"OpenAPI schema written to {output}")


if __name__ == "__main__":
    main()
