.PHONY: help setup install dev mcp test coverage format format-check lint typecheck pre-commit openapi \
       docker-build docker-dev docker-down clean

UV := uv

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-16s\033[0m %s\n", $$1, $$2}'

# Setup
setup: ## Create the venv from the lockfile and install everything (first run)
	@which $(UV) > /dev/null || (echo "uv is required: https://docs.astral.sh/uv/" && exit 1)
	[ -f .env ] || cp .env.example .env
	$(UV) sync --all-extras

install: ## Re-sync dependencies from the lockfile
	$(UV) sync --all-extras

# Run
dev: ## Start the HTTP dev server with reload
	$(UV) run uvicorn --factory app.main:create_app --reload --host 0.0.0.0 --port 8000

mcp: ## Start the MCP server (stdio)
	$(UV) run python -m app.mcp_server

# Test
test: ## Run all tests with coverage
	$(UV) run pytest

coverage: ## Tests with an HTML coverage report
	$(UV) run pytest --cov-report=html
	@echo "report: htmlcov/index.html"

# Quality
format: ## Format and auto-fix with ruff
	$(UV) run ruff format src tests
	$(UV) run ruff check --fix src tests

format-check: ## Verify formatting without writing
	$(UV) run ruff format --check src tests

lint: ## Lint with ruff
	$(UV) run ruff check src tests

typecheck: ## Type-check with mypy --strict
	$(UV) run mypy

pre-commit: format-check lint typecheck test ## All quality gates (R-GATE-FORMAT, LINT, TYPECHECK, TEST)
	@echo "all quality gates passed"

openapi: ## Write openapi.json from the app
	$(UV) run python -c "import json; from app.main import create_app; print(json.dumps(create_app().openapi(), indent=2))" > openapi.json
	@echo "wrote openapi.json"

# Docker
docker-build: ## Build the image
	docker build -t said-py-server .

docker-dev: ## Start api + postgres
	docker compose up

docker-down: ## Stop all services
	docker compose down

clean: ## Remove caches and build artifacts
	rm -rf .pytest_cache .ruff_cache .mypy_cache htmlcov .coverage openapi.json
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
