# python-template

FastAPI service template with a layered architecture, managed by uv.

## Commands

```bash
make install-dev   # uv sync (creates .venv, installs dev group)
make dev           # run API with reload (http://127.0.0.1:8000)
make test          # pytest with coverage
make lint          # ruff check + format check
make typecheck     # mypy over src/ and tests/
make check         # lint + typecheck + test — run before committing
```

Single test: `uv run pytest tests/test_items.py::TestItemEndpoints::test_create_item`

## Architecture

Strict layering — imports must only point downward:

- `api/` (routes, schemas, middleware, DI) → `services/` → `repositories/` → storage
- `models/` (domain entities + Create/Update shapes) and `exceptions.py` (domain
  errors) are shared by all layers and import from none of them.
- The `api` layer is the only place with HTTP semantics. Domain errors from
  `exceptions.py` are mapped to status codes in `api/exceptions.py`.
- Never import from `python_template.api` inside `services/`, `repositories/`,
  or `models/`.

Singletons (repos, services) are created in `api/lifespan.py`, stored in the
typed `AppState` container, and injected into routes via `api/dependencies.py`
(`ItemServiceDep` etc.). To add a new entity, follow the Item example:
model → repository → service → routes → wire up in dependencies + lifespan → tests.

## Conventions

- Config comes only from `Settings` (`config.py`), accessed via `get_settings()`;
  never read `os.environ` directly.
- All code is strictly typed (mypy strict, including tests).
- The Item files are example code demonstrating the patterns — replaceable.
