#!/usr/bin/env python3
"""Project bootstrap script - run once after cloning, then it self-destructs.

This script:
1. Prompts for project name, description, author
2. Asks for project type: service (FastAPI) or library (pip package)
3. Renames folders and updates all file contents
4. Copies config examples to real files
5. Strips API/Docker/server config for library mode
6. Generates a fresh README
7. Self-destructs

To revert and try again: git checkout . && git clean -fd
"""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path
from typing import Any

# === Constants ===
ROOT = Path(__file__).parent.resolve()
TEMPLATE_SNAKE = "python_template"
TEMPLATE_KEBAB = "python-template"
TEMPLATE_UPPER = "PYTHON_TEMPLATE"

# Paths to skip during string replacement (binary, lock files, etc.)
SKIP_PATTERNS = {
    ".git",
    "__pycache__",
    ".venv",
    "venv",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "*.pyc",
    "*.pyo",
    "*.egg-info",
    "uv.lock",
    "bootstrap.py",  # this script self-destructs
    ".vscode",  # will be created from .vscode.example
    ".env",  # will be created from env.example
}

# Reserved names that cannot be used as project names
RESERVED_NAMES = {
    "test",
    "tests",
    "setup",
    "bootstrap",
    "api",
    "src",
    "build",
    "dist",
    "config",
    "settings",
    "main",
    "app",
    "python",
    "pip",
    "uv",
}


# === Utility Functions ===
def print_header(text: str) -> None:
    """Print a styled header."""
    print(f"\n{'─' * 50}")
    print(f"  {text}")
    print(f"{'─' * 50}\n")


def print_step(text: str) -> None:
    """Print a step with checkmark."""
    print(f"  ✓ {text}")


def print_error(text: str) -> None:
    """Print an error message."""
    print(f"  ✗ Error: {text}", file=sys.stderr)


# === Validation ===
def validate_name(name: str) -> tuple[bool, str]:
    """Validate project name.

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not name:
        return False, "Name cannot be empty"

    if not re.match(r"^[a-z][a-z0-9_]*$", name):
        return False, (
            "Name must start with a lowercase letter and contain only "
            "lowercase letters, numbers, and underscores"
        )

    if name in RESERVED_NAMES:
        return False, f"'{name}' is a reserved name"

    if len(name) > 50:
        return False, "Name is too long (max 50 characters)"

    return True, ""


# === User Input ===
def prompt_user() -> dict[str, Any]:
    """Gather project configuration from user."""
    print_header("Python Template Setup")

    # Project name
    while True:
        name = input("Project name (lowercase, underscores ok): ").strip()
        is_valid, error = validate_name(name)
        if is_valid:
            break
        print_error(error)

    # Description
    description = input("Description [A Python project]: ").strip()
    if not description:
        description = "A Python project"

    # Author
    author = input("Author (Name <email>) []: ").strip()

    # Project type
    print("\nProject type:")
    print("  [1] service  - FastAPI web service with Docker")
    print("  [2] library  - Pip-installable package (no API/Docker)")

    while True:
        choice = input("\nChoice [1]: ").strip()
        if choice in ("", "1"):
            mode = "service"
            break
        if choice == "2":
            mode = "library"
            break
        print_error("Please enter 1 or 2")

    return {
        "name": name,
        "description": description,
        "author": author,
        "mode": mode,
    }


# === File Discovery ===
def should_skip(path: Path) -> bool:
    """Check if a path should be skipped during processing."""
    for pattern in SKIP_PATTERNS:
        if pattern.startswith("*"):
            if path.match(pattern):
                return True
        elif pattern in path.parts:
            return True
    return False


def get_all_files() -> list[Path]:
    """Get all text files that need string replacement."""
    files = []
    for path in ROOT.rglob("*"):
        if path.is_file() and not should_skip(path):
            try:
                path.read_text(encoding="utf-8")
                files.append(path)
            except (UnicodeDecodeError, PermissionError):
                pass
    return files


# === String Replacement ===
def rename_in_file(path: Path, replacements: dict[str, str]) -> bool:
    """Replace all patterns in a single file.

    Returns:
        True if file was modified, False otherwise
    """
    try:
        content = path.read_text(encoding="utf-8")
        original = content

        for old, new in replacements.items():
            content = content.replace(old, new)

        if content != original:
            path.write_text(content, encoding="utf-8")
            return True
        return False
    except (UnicodeDecodeError, PermissionError):
        return False


# === Folder Operations ===
def rename_folder(old: Path, new: Path) -> None:
    """Rename a folder.

    If the destination already exists (from a previous interrupted run),
    remove it first to ensure a clean rename.
    """
    if new.exists():
        shutil.rmtree(new)
    if old.exists():
        shutil.move(old, new)


# === Copy Operations ===
def copy_examples(is_library: bool) -> None:
    """Copy .vscode.example -> .vscode and (for services) env.example -> .env."""
    vscode_example = ROOT / ".vscode.example"
    vscode_target = ROOT / ".vscode"
    if vscode_example.exists() and not vscode_target.exists():
        shutil.copytree(vscode_example, vscode_target)

    # Libraries have no server, so no .env; env.example is deleted later.
    if not is_library:
        env_example = ROOT / "env.example"
        env_target = ROOT / ".env"
        if env_example.exists() and not env_target.exists():
            shutil.copy2(env_example, env_target)


# === Delete Operations ===
def delete_paths(paths: list[Path]) -> None:
    """Delete files and folders."""
    for path in paths:
        if path.exists():
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()


# === Library Mode Stripping ===
def strip_for_library(snake_name: str) -> None:
    """Remove service-only components for library mode."""
    src = ROOT / "src" / snake_name
    delete_paths(
        [
            # HTTP layer and server-only modules
            src / "api",
            src / "config.py",
            src / "logging.py",
            src / "debug.py",
            # Docker files
            ROOT / "Dockerfile",
            ROOT / "docker-compose.yml",
            ROOT / ".dockerignore",
            # Item example files
            src / "models" / "items.py",
            src / "repositories" / "items.py",
            src / "services" / "items.py",
            # Tests that depend on the API
            ROOT / "tests" / "test_health.py",
            ROOT / "tests" / "test_items.py",
        ]
    )

    update_init_files_for_library(snake_name)
    update_pyproject_for_library()
    write_library_makefile(snake_name)
    write_library_launch_json()
    regenerate_conftest()
    create_sample_test(snake_name)


def update_init_files_for_library(snake_name: str) -> None:
    """Update __init__.py files to remove Item-related imports."""
    repos_init = ROOT / "src" / snake_name / "repositories" / "__init__.py"
    repos_init.write_text(
        f'''"""Repository layer for data access.

The repository pattern separates data access logic from business logic,
making it easy to swap storage backends (in-memory, MongoDB, PostgreSQL, etc.).
"""

from __future__ import annotations

from {snake_name}.repositories.base import BaseRepository
from {snake_name}.repositories.memory import InMemoryRepository

__all__ = [
    "BaseRepository",
    "InMemoryRepository",
]
''',
        encoding="utf-8",
    )

    services_init = ROOT / "src" / snake_name / "services" / "__init__.py"
    services_init.write_text(
        f'''"""Services package - business logic layer."""

from {snake_name}.services.base import BaseService

__all__ = ["BaseService"]
''',
        encoding="utf-8",
    )

    models_init = ROOT / "src" / snake_name / "models" / "__init__.py"
    models_init.write_text(
        '''"""Domain models package."""

from __future__ import annotations

# Add your domain models here
''',
        encoding="utf-8",
    )


def update_pyproject_for_library() -> None:
    """Remove service-only dependencies and config from pyproject.toml."""
    pyproject = ROOT / "pyproject.toml"
    content = pyproject.read_text(encoding="utf-8")

    for line in (
        # Runtime dependencies only needed by the API server
        '    "fastapi>=0.115.0",\n',
        '    "pydantic-settings>=2.7.0",\n',
        '    "uvicorn>=0.34.0",\n',
        # Dev dependencies only needed by the API server
        '    "debugpy>=1.8.0",\n',
        '    "httpx2>=2.0.0",  # used by fastapi.testclient (starlette >= 1.0)\n',
        # Docker files in the sdist
        '    "Dockerfile",\n',
        '    ".dockerignore",\n',
    ):
        content = content.replace(line, "")

    pyproject.write_text(content, encoding="utf-8")


def write_library_makefile(snake_name: str) -> None:
    """Replace the Makefile with a library-mode variant (no server/Docker)."""
    makefile = ROOT / "Makefile"
    library_makefile = f"""SHELL := /bin/bash

UV ?= uv

.PHONY: help install install-dev test lint format typecheck check pre-commit lock clean

help:
\t@echo "Setup:"
\t@echo "  install      Install runtime dependencies into .venv (uv sync --no-dev)"
\t@echo "  install-dev  Install runtime + dev dependencies into .venv (uv sync)"
\t@echo "  lock         Re-resolve and update uv.lock"
\t@echo ""
\t@echo "Development:"
\t@echo "  test         Run test suite with coverage"
\t@echo "  lint         Check code with ruff (lint + format check)"
\t@echo "  format       Format code and fix lint issues with ruff"
\t@echo "  typecheck    Type check with mypy"
\t@echo "  check        Run lint, typecheck, and test"
\t@echo "  pre-commit   Run pre-commit hooks on all files"
\t@echo ""
\t@echo "Maintenance:"
\t@echo "  clean        Remove build artifacts and venv"

install:
\t$(UV) sync --no-dev

install-dev:
\t$(UV) sync

lock:
\t$(UV) lock

test:
\t$(UV) run pytest --cov={snake_name}

lint:
\t$(UV) run ruff check .
\t$(UV) run ruff format --check .

format:
\t$(UV) run ruff format .
\t$(UV) run ruff check --fix .

typecheck:
\t$(UV) run mypy

check: lint typecheck test

pre-commit:
\t$(UV) run pre-commit run --all-files

clean:
\trm -rf .venv build dist *.egg-info .pytest_cache .mypy_cache .ruff_cache \\
\t\t.coverage coverage.xml htmlcov
"""
    makefile.write_text(library_makefile, encoding="utf-8")


def write_library_launch_json() -> None:
    """Replace .vscode/launch.json with a library-mode variant (no server)."""
    launch = ROOT / ".vscode" / "launch.json"
    if not launch.parent.exists():
        return
    launch.write_text(
        """{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: Current File",
      "type": "debugpy",
      "request": "launch",
      "program": "${file}",
      "console": "integratedTerminal"
    }
  ]
}
""",
        encoding="utf-8",
    )


def regenerate_conftest() -> None:
    """Create minimal conftest.py for library mode."""
    conftest = ROOT / "tests" / "conftest.py"
    conftest.write_text(
        '''"""Pytest fixtures for testing."""

from __future__ import annotations

# Add project-specific fixtures here
''',
        encoding="utf-8",
    )


def create_sample_test(snake_name: str) -> None:
    """Create a sample test file for library mode."""
    test_file = ROOT / "tests" / "test_sample.py"
    test_file.write_text(
        f'''"""Sample tests for {snake_name}."""

from __future__ import annotations


def test_import() -> None:
    """Test that the package can be imported."""
    import {snake_name}

    assert hasattr({snake_name}, "__version__")
''',
        encoding="utf-8",
    )


# === README Generation ===
def generate_readme(config: dict[str, Any], is_library: bool) -> None:
    """Generate minimal project README."""
    name = config["name"]
    kebab_name = name.replace("_", "-")
    description = config["description"]

    if is_library:
        readme_content = f"""# {kebab_name}

{description}

## Installation

```bash
pip install {kebab_name}
```

Or for development:

```bash
git clone https://github.com/your-username/{kebab_name}.git
cd {kebab_name}
make install-dev
```

## Usage

```python
from {name} import ...
```

## Development

```bash
make install-dev  # Install with dev dependencies
make test         # Run tests
make check        # Run lint, typecheck, and tests
```

## License

MIT License
"""
    else:
        readme_content = f"""# {kebab_name}

{description}

## Quick Start

```bash
# Install dependencies (creates .venv)
make install-dev

# Start development server
make dev
```

Open http://127.0.0.1:8000/docs for the API documentation.

## Development

```bash
make dev          # Run with hot reload
make test         # Run tests
make check        # Run lint, typecheck, and tests
make docker-dev   # Run in Docker with debugpy
```

Run `make help` for all available commands.

## Project Structure

```
{kebab_name}/
├── src/{name}/
│   ├── api/           # HTTP layer (routes, schemas, middleware)
│   ├── services/      # Business logic
│   ├── repositories/  # Data access
│   ├── models/        # Domain entities
│   └── exceptions.py  # Domain errors
├── tests/
├── Dockerfile
└── docker-compose.yml
```

## License

MIT License
"""

    readme = ROOT / "README.md"
    readme.write_text(readme_content, encoding="utf-8")


# === Metadata Updates ===
def update_pyproject_metadata(config: dict[str, Any]) -> None:
    """Update description and authors in pyproject.toml."""
    pyproject = ROOT / "pyproject.toml"
    content = pyproject.read_text(encoding="utf-8")

    content = re.sub(
        r'description = ".*?"',
        f'description = "{config["description"]}"',
        content,
    )

    if config["author"]:
        author = config["author"]
        email_match = re.match(r"(.+?)\s*<(.+?)>", author)
        if email_match:
            author_name, email = email_match.groups()
            author_entry = (
                f'{{name = "{author_name.strip()}", email = "{email.strip()}"}}'
            )
        else:
            author_entry = f'{{name = "{author}"}}'
        content = re.sub(
            r"authors = \[\]",
            f"authors = [{author_entry}]",
            content,
        )

    pyproject.write_text(content, encoding="utf-8")


# === Main ===
def main() -> None:
    """Run the bootstrap process."""
    config = prompt_user()

    snake_name = config["name"]
    kebab_name = snake_name.replace("_", "-")
    upper_name = snake_name.upper()

    is_library = config["mode"] == "library"
    mode_str = "library" if is_library else "service"

    print_header(f"Creating {snake_name} ({mode_str} mode)")

    replacements = {
        TEMPLATE_SNAKE: snake_name,
        TEMPLATE_KEBAB: kebab_name,
        TEMPLATE_UPPER: upper_name,
    }

    # 1. Rename source folder first
    old_src = ROOT / "src" / TEMPLATE_SNAKE
    new_src = ROOT / "src" / snake_name
    if old_src.exists():
        rename_folder(old_src, new_src)
        print_step(f"Renamed src/{TEMPLATE_SNAKE} -> src/{snake_name}")

    # 2. Replace strings in all files
    modified_count = sum(
        1 for file in get_all_files() if rename_in_file(file, replacements)
    )
    print_step(f"Updated {modified_count} files")

    # 3. Copy examples
    copy_examples(is_library)
    print_step("Copied .vscode.example -> .vscode")
    if not is_library:
        print_step("Copied env.example -> .env")

    # 4. Delete example sources
    delete_paths([ROOT / ".vscode.example", ROOT / "env.example"])
    print_step("Removed .vscode.example and env.example")

    # 5. Library mode stripping
    if is_library:
        strip_for_library(snake_name)
        print_step(f"Removed API layer (src/{snake_name}/api) and server config")
        print_step("Removed Docker files")
        print_step("Updated pyproject.toml and Makefile for library mode")
        print_step("Created sample test file")

    # 6. Update pyproject.toml metadata
    update_pyproject_metadata(config)
    print_step("Updated pyproject.toml metadata")

    # 7. Generate new README
    generate_readme(config, is_library)
    print_step("Generated README.md")

    # 8. Delete uv.lock (dependencies changed; `make install-dev` regenerates it)
    uv_lock = ROOT / "uv.lock"
    if uv_lock.exists():
        uv_lock.unlink()
        print_step("Removed uv.lock (regenerated on next uv sync)")

    # 9. Self-destruct
    bootstrap_script = ROOT / "bootstrap.py"
    if bootstrap_script.exists():
        bootstrap_script.unlink()
        print_step("Removed bootstrap.py")

    # Done!
    print_header("Setup Complete!")
    print("Next steps:")
    print("  make install-dev")
    if is_library:
        print("  make check")
    else:
        print("  make dev")
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled.")
        sys.exit(1)
