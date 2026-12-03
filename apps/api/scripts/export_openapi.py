"""Write the API's OpenAPI schema to a file, so the front end can generate types from it
without a running server (locally or in CI).

Usage: uv run python -m scripts.export_openapi [output_path]
"""

import json
import sys
from pathlib import Path

from app.main import api

DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "openapi.json"


def main() -> None:
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUTPUT
    output.write_text(json.dumps(api.openapi(), indent=2) + "\n")
    print(f"OpenAPI schema written to {output}")


if __name__ == "__main__":
    main()
