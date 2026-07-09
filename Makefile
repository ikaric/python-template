SHELL := /bin/bash

UV ?= uv

.PHONY: help install install-dev dev prod run test lint format typecheck check pre-commit lock clean docker-build docker-clean docker-run docker-dev docker-down docker-down-volumes

help:
	@echo "Setup:"
	@echo "  install      Install runtime dependencies into .venv (uv sync --no-dev)"
	@echo "  install-dev  Install runtime + dev dependencies into .venv (uv sync)"
	@echo "  lock         Re-resolve and update uv.lock"
	@echo ""
	@echo "Development:"
	@echo "  dev          Run API server with reload"
	@echo "  prod         Run API server (no reload)"
	@echo "  run          Alias for 'prod'"
	@echo "  test         Run test suite with coverage"
	@echo "  lint         Check code with ruff (lint + format check)"
	@echo "  format       Format code and fix lint issues with ruff"
	@echo "  typecheck    Type check with mypy"
	@echo "  check        Run lint, typecheck, and test"
	@echo "  pre-commit   Run pre-commit hooks on all files"
	@echo ""
	@echo "Docker:"
	@echo "  docker-build Build Docker image"
	@echo "  docker-run   Build and run production container"
	@echo "  docker-dev   Build and run development container (debugpy on :5678)"
	@echo "  docker-down  Stop and remove containers"
	@echo "  docker-down-volumes  Stop containers and remove volumes"
	@echo ""
	@echo "Maintenance:"
	@echo "  clean        Remove build artifacts and venv"

install:
	$(UV) sync --no-dev

install-dev:
	$(UV) sync

lock:
	$(UV) lock

dev:
	PYTHON_TEMPLATE_RELOAD=1 $(UV) run -m python_template.api

prod:
	$(UV) run -m python_template.api

run: prod

test:
	$(UV) run pytest --cov=python_template

lint:
	$(UV) run ruff check .
	$(UV) run ruff format --check .

format:
	$(UV) run ruff format .
	$(UV) run ruff check --fix .

typecheck:
	$(UV) run mypy

check: lint typecheck test

pre-commit:
	$(UV) run pre-commit run --all-files

docker-build:
	docker build -t python-template:latest --target runtime .

docker-clean:
	@docker compose down >/dev/null 2>&1 || true

docker-run:
	@$(MAKE) docker-clean
	docker compose up -d --build api

docker-dev:
	@$(MAKE) docker-clean
	docker compose --profile dev up -d --build api-dev

docker-down:
	@docker compose down

docker-down-volumes:
	@docker compose down -v

clean:
	rm -rf .venv build dist *.egg-info .pytest_cache .mypy_cache .ruff_cache .coverage coverage.xml htmlcov
