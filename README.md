<a id="top"></a>
<div align="center">

# 🐍 Python Template

### Production-ready Python project template with layered architecture and modern tooling
Clone → Configure → Build

[Quick Start](#quick-start) • [Architecture](#architecture) • [Configuration](#configuration) • [Docker](#docker) • [API Reference](#api-reference)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![uv](https://img.shields.io/badge/uv-Package%20Manager-DE5FE9)](https://docs.astral.sh/uv/)
[![Ruff](https://img.shields.io/badge/Ruff-Linter-D7FF64?logo=ruff&logoColor=black)](https://docs.astral.sh/ruff/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](https://docker.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## Overview

This template provides a solid foundation for building Python web services. It includes:

- **Layered architecture** — Routes, services, repositories with clear separation of concerns; domain models and errors are transport-agnostic
- **Type safety** — Strict mypy configuration (source *and* tests) with Pydantic validation throughout
- **Fast tooling** — uv with lockfile-based `uv sync`, Ruff for linting/formatting
- **Docker-ready** — Lockfile-reproducible multi-stage build; slim production image containing only the venv
- **Observability** — Structured JSON logging with request IDs and per-request access logs
- **Testing** — pytest with async support and coverage reporting
- **Debugging** — VS Code + debugpy integration for local and containerized development

The example Item API demonstrates the patterns. Delete it and add your own domain logic.

---

## Quick Start

**Prerequisites:** Python 3.12+, [uv](https://docs.astral.sh/uv/getting-started/installation/), Docker (optional)

```bash
# Clone and enter the project
git clone https://github.com/your-username/your-project.git
cd your-project

# Copy configuration files
cp env.example .env
cp -r .vscode.example .vscode

# Install dependencies and start the server
make install-dev
make dev
```

Open http://127.0.0.1:8000/docs to see the interactive API documentation.

**Other useful commands:**

```bash
make test        # Run tests with coverage
make check       # Run lint, typecheck, and tests
make docker-dev  # Run in Docker with hot reload + debugpy
```

Run `make help` to see all available commands.

---

## Project Structure

```
your-project/
├── src/your_package/
│   ├── config.py              # Environment configuration (pydantic-settings)
│   ├── logging.py             # Structured logging (JSON/pretty)
│   ├── debug.py               # Debugpy integration
│   ├── exceptions.py          # Domain errors (no HTTP semantics)
│   │
│   ├── models/                # Domain entities + Create/Update shapes
│   │   └── items.py
│   │
│   ├── repositories/          # Data access layer
│   │   ├── base.py            # BaseRepository interface
│   │   ├── memory.py          # InMemoryRepository (dict-based)
│   │   └── items.py           # ItemRepository
│   │
│   ├── services/              # Business logic layer
│   │   ├── base.py            # BaseService[T, CreateT, UpdateT]
│   │   └── items.py           # ItemService
│   │
│   └── api/                   # HTTP layer
│       ├── app.py             # FastAPI application factory
│       ├── asgi.py            # ASGI entrypoint
│       ├── __main__.py        # `python -m your_package.api` server runner
│       ├── lifespan.py        # Startup/shutdown lifecycle
│       ├── dependencies.py    # Typed dependency injection
│       ├── exceptions.py      # Domain error → HTTP response mapping
│       ├── middleware.py      # Request IDs + access logging
│       ├── schemas/           # HTTP envelopes (errors, health, pagination)
│       └── routes/            # Endpoint definitions
│
├── tests/                     # Test suite
├── pyproject.toml             # Dependencies and tool configuration
├── uv.lock                    # Locked dependency versions
├── Makefile                   # Development commands
├── Dockerfile                 # Multi-stage container build
├── docker-compose.yml         # Container orchestration
└── .pre-commit-config.yaml    # Pre-commit hooks
```

---

## Architecture

The template follows a layered architecture that keeps concerns separated:

```mermaid
flowchart TB
    subgraph api[API Layer]
        Routes[Routes]
        Schemas[Schemas]
    end

    subgraph business[Business Layer]
        Services[Services]
        Models[Models]
    end

    subgraph data[Data Layer]
        Repos[Repositories]
        Storage[(Storage)]
    end

    Client([HTTP Request]) --> Routes
    Routes <--> Schemas
    Routes --> Services
    Services --> Models
    Services --> Repos
    Repos --> Storage
    Repos -.->|swappable| DB[(Database)]

    style api fill:none,color:#fff
    style business fill:none,color:#fff
    style data fill:none,color:#fff
```

**Layer responsibilities:**

| Layer | Purpose | Example |
|-------|---------|---------|
| **Routes** | HTTP handlers, request/response | `GET /v1/items/{id}` |
| **Schemas** | HTTP envelopes (errors, pagination) | `Page[Item]`, `ErrorResponse` |
| **Services** | Business logic, orchestration | `ItemService.get_or_raise()` |
| **Repositories** | Data access abstraction | `ItemRepository.create()` |
| **Models** | Domain entities + Create/Update shapes | `Item`, `ItemCreate`, `ItemUpdate` |

Imports only point downward (api → services → repositories). Domain errors
(`exceptions.py`) carry no HTTP status codes; the API layer maps them to
responses in `api/exceptions.py`. This keeps services and repositories fully
reusable outside HTTP — CLIs, workers, tests.

**Request flow:**

```mermaid
sequenceDiagram
    participant C as Client
    participant R as Route
    participant S as Service
    participant Repo as Repository
    participant DB as Storage

    C->>R: HTTP Request
    R->>R: Validate with Schema
    R->>S: service.create(data)
    S->>Repo: repo.create(data)
    Repo->>DB: Insert
    DB-->>Repo: Entity
    Repo-->>S: Item
    S-->>R: Item
    R-->>C: JSON Response
```

**Why this pattern?**

- Routes stay thin — easy to test, easy to read
- Services are testable — mock the repository, test business logic in isolation
- Repositories are swappable — change storage without touching services or routes

---

## Configuration

Environment variables are managed with [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/). Copy `env.example` to `.env` and customize:

| Variable | Default | Description |
|----------|---------|-------------|
| `PYTHON_TEMPLATE_HOST` | `127.0.0.1` | Server bind address |
| `PYTHON_TEMPLATE_PORT` | `8000` | Server port |
| `PYTHON_TEMPLATE_RELOAD` | `0` | Auto-reload on code changes (`make dev` sets it) |
| `PYTHON_TEMPLATE_CORS_ORIGINS` | `[]` | Allowed CORS origins (JSON list); empty disables CORS |
| `PYTHON_TEMPLATE_LOG_LEVEL` | `info` | `debug`, `info`, `warning`, `error`, `critical` |
| `PYTHON_TEMPLATE_LOG_FORMAT` | `json` | `json` (production) or `pretty` (development) |
| `PYTHON_TEMPLATE_DEBUGPY` | `0` | Enable debugpy (`0` or `1`) |

**Adding new settings:**

```python
# src/your_package/config.py
class Settings(BaseSettings):
    database_url: str = Field(default="sqlite:///./app.db")
```

```python
# Usage
from your_package.config import get_settings
db = create_engine(get_settings().database_url)
```

Settings are read through the cached `get_settings()` accessor, so imports stay
side-effect free and tests can reset config with `get_settings.cache_clear()`.

---

## Development Workflow

### Adding a New Domain Entity

Follow this pattern to add new features (example: `users`):

```mermaid
flowchart LR
    A[1. Model] --> B[2. Repository]
    B --> C[3. Service]
    C --> D[4. Routes]
    D --> E[5. Wire Up]
    E --> F[6. Tests]
```

**1. Model** — Define the domain entity and its create/update shapes

```python
# src/your_package/models/users.py
class User(BaseModel):
    id: str
    email: str
    name: str
    created_at: datetime

class UserCreate(BaseModel):
    email: EmailStr
    name: str = Field(min_length=1, max_length=100)

class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
```

**2. Repository** — Data access

```python
# src/your_package/repositories/users.py
class UserRepository(InMemoryRepository[User, UserCreate, UserUpdate]):
    def __init__(self) -> None:
        super().__init__(User)

    async def find_by_email(self, email: str) -> User | None:
        for item in self._data.values():
            if item.get("email") == email:
                return self._to_model(item)
        return None
```

**3. Service** — Business logic

```python
# src/your_package/services/users.py
class UserService(BaseService[User, UserCreate, UserUpdate]):
    def __init__(self, repository: UserRepository) -> None:
        super().__init__(repository)
        self._user_repo = repository

    async def get_by_email(self, email: str) -> User | None:
        return await self._user_repo.find_by_email(email)
```

**4. Routes** — HTTP endpoints

```python
# src/your_package/api/routes/users.py
router = APIRouter(prefix="/users", tags=["users"])

@router.post("", status_code=status.HTTP_201_CREATED)
async def create_user(data: UserCreate, service: UserServiceDep) -> User:
    return await service.create(data)
```

**5. Wire it up** — Add to dependencies and lifespan

```python
# src/your_package/api/dependencies.py
@dataclass
class AppState:
    item_repository: ItemRepository
    item_service: ItemService
    user_repository: UserRepository  # Add new
    user_service: UserService        # Add new
```

**6. Write tests** — Repository, service, and endpoint tests

```python
# tests/test_users.py
def test_create_user(client: TestClient) -> None:
    response = client.post("/v1/users", json={"email": "test@example.com", "name": "Test"})
    assert response.status_code == 201
```

---

## Swapping to a Database

The repository pattern makes database integration straightforward. The services and routes don't change.

**MongoDB example:**

```python
class MongoRepository[T: BaseModel, CreateT: BaseModel, UpdateT: BaseModel](
    BaseRepository[T, CreateT, UpdateT]
):
    def __init__(self, collection: AsyncIOMotorCollection, model_type: type[T]) -> None:
        self._collection = collection
        self._model_type = model_type

    async def get(self, id: str) -> T | None:
        doc = await self._collection.find_one({"_id": id})
        return self._model_type.model_validate(doc) if doc else None

    # ... implement other methods
```

**Migration steps:**

1. Install database driver (`motor`, `asyncpg`, `sqlalchemy`, etc.)
2. Create database-specific repository implementing `BaseRepository`
3. Update `lifespan.py` to initialize database connection
4. Swap repository in `AppState`
5. Services and routes remain unchanged

---

## Docker

The Dockerfile provides two targets, both installed from `uv.lock` for
reproducible builds:

| Target | Command | Features |
|--------|---------|----------|
| `runtime` | `make docker-run` | Multi-stage build; slim final image with only the venv, non-root user |
| `runtime-dev` | `make docker-dev` | Hot reload, debugpy on port 5678, source mounted |

```bash
make docker-build  # Build production image
make docker-run    # Run production container
make docker-dev    # Run development container
make docker-down   # Stop containers
```

---

## Debugging

### Local (VS Code)

1. Copy `.vscode.example` to `.vscode`
2. Set breakpoints
3. Press `F5` → Select **"Python: FastAPI"**

### Docker (Remote)

1. Start dev container: `make docker-dev`
2. Press `F5` → Select **"Attach (Docker dev)"**
3. Breakpoints work inside the container

---

## API Reference

### Health Check

```
GET /healthz
```

```json
{"status": "ok", "version": "0.1.0"}
```

### Items API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/v1/items` | List items (paginated envelope: `items`, `total`, `skip`, `limit`) |
| `GET` | `/v1/items/{id}` | Get item by ID |
| `POST` | `/v1/items` | Create item |
| `PATCH` | `/v1/items/{id}` | Partially update item (only provided fields change) |
| `DELETE` | `/v1/items/{id}` | Delete item |

Every response carries an `X-Request-ID` header (client-supplied values are
honored) and is logged with method, path, status, and duration.

**Interactive docs:** http://127.0.0.1:8000/docs

---

## Using This Template

### Bootstrap Script

Run the interactive bootstrap script to configure your project:

```bash
git clone https://github.com/ikaric/python-template.git my-project
cd my-project
python3 bootstrap.py
```

The script will prompt you for:

| Prompt | Description |
|--------|-------------|
| **Project name** | Lowercase with underscores (e.g., `inventory_service`) |
| **Description** | Short project description |
| **Author** | Name and email (e.g., `Jane Doe <jane@example.com>`) |
| **Project type** | `service` or `library` |

**Project types:**

| Type | Description |
|------|-------------|
| `service` | Full FastAPI web service with Docker, API layer, and all dependencies |
| `library` | Pip-installable package — removes API, Docker, server config, and their dependencies |

**What the script does:**

- Renames `src/python_template/` to `src/your_project/`
- Updates all imports and references across the codebase
- Copies `env.example` → `.env` and `.vscode.example/` → `.vscode/`
- Updates `pyproject.toml` with your project metadata
- Generates a fresh README
- Self-destructs after completion

**To revert and try again:**

```bash
git checkout . && git clean -fd
```

This restores all files to their original state so you can re-run the setup.

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">

Made with :heart: for the Python community

[Back to top](#top)

</div>
