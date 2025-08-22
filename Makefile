.PHONY: install run-gateway setup-db seed-db test clean tail-log sync

# Install uv if not present
install-uv:
	@which uv > /dev/null || (echo "Installing uv..." && curl -LsSf https://astral.sh/uv/install.sh | sh)

# Install dependencies for gateway service using uv
install: install-uv
	cd gateway && uv sync

# Sync dependencies (faster than install for existing projects)
sync: install-uv
	cd gateway && uv sync

# Run the gateway service with auto-reload using uv
run-gateway: install-uv
	cd gateway && uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --log-config=logging.conf

# Setup database schema
setup-db:
	psql $(DATABASE_URL) -f gateway/sql/schema.sql

# Seed database with test data
seed-db:
	psql $(DATABASE_URL) -f gateway/sql/seed_data.sql

# Run tests using uv
test: install-uv
	cd gateway && uv run pytest tests/ -v

# Clean compiled Python files
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

# Tail the development log file
tail-log:
	tail -f gateway/dev.log

# Run all setup steps
setup: sync setup-db seed-db
	@echo "Gateway service setup complete"

# Default database URL if not set
DATABASE_URL ?= postgresql://postgres:password@localhost:5432/dmart