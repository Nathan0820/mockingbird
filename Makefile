.PHONY: setup dev server web check check-server check-web

setup:
	cd server && uv sync --locked
	cd web && npm ci

# Runs both until Ctrl+C.
dev:
	@$(MAKE) -j2 server web

server:
	cd server && uv run alembic upgrade head
	cd server && APP_ENV=local DEV_LOGIN=1 uv run uvicorn app.main:create_app --factory --reload --reload-dir app --port 8000

web:
	cd web && npm run dev

check: check-server check-web

check-server:
	cd server && uv run ruff check . && uv run ruff format --check . && uv run pytest -q

check-web:
	cd web && npm run lint && npm test && npm run build
