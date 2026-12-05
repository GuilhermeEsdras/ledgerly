"""Entry point for Vercel and `fastapi dev`: the one place that reads the environment."""

from app.interfaces.http.app import create_app
from app.settings import get_settings

app = create_app(get_settings())
