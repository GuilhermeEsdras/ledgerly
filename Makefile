# Common tasks. Run `make help` to list them.
.DEFAULT_GOAL := help
API := apps/api
WEB := apps/web

.PHONY: help install db db-down dev-api dev-web migrate migration test lint format openapi check

help: ## List available tasks
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  make %-10s %s\n", $$1, $$2}'

install: ## Install API and web dependencies
	cd $(API) && uv sync
	cd $(WEB) && pnpm install

db: ## Start local Postgres (Docker)
	docker compose up -d db

db-down: ## Stop local Postgres
	docker compose down

dev-api: ## Run the API with auto-reload on :8000
	cd $(API) && uv run fastapi dev app/main.py --port 8000

dev-web: ## Run the Nuxt app on :3000 (open http://localhost:3000/ledgerly/)
	cd $(WEB) && pnpm dev

migrate: ## Apply database migrations
	cd $(API) && uv run alembic upgrade head

migration: ## Create a migration from model changes: make migration m="create accounts"
	cd $(API) && uv run alembic revision --autogenerate -m "$(m)"

test: ## Run API and web tests
	cd $(API) && uv run pytest
	cd $(WEB) && pnpm test

lint: ## Lint API and web
	cd $(API) && uv run ruff check . && uv run ruff format --check .
	cd $(WEB) && pnpm lint && pnpm typecheck

format: ## Auto-format the API code
	cd $(API) && uv run ruff check --fix . && uv run ruff format .

openapi: ## Export the API schema and regenerate the web's TypeScript types
	cd $(API) && uv run python -m scripts.export_openapi
	cd $(WEB) && pnpm gen:api

check: lint test ## Everything CI runs (lint, typecheck, tests)
