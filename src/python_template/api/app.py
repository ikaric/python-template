"""FastAPI application factory.

Creates and configures the FastAPI application with:
- Lifespan context for startup/shutdown
- Exception handlers
- Middleware (request context, optional CORS)
- API routes
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from python_template import __version__
from python_template.api.exceptions import register_exception_handlers
from python_template.api.lifespan import lifespan
from python_template.api.middleware import RequestContextMiddleware
from python_template.api.routes import build_router
from python_template.config import get_settings


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title="python-template",
        description="A reusable Python project template with FastAPI",
        version=__version__,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # Middleware (added last = outermost, so request context wraps CORS)
    if settings.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
    app.add_middleware(RequestContextMiddleware)

    # Register exception handlers
    register_exception_handlers(app)

    # Include API routes
    app.include_router(build_router())

    return app
