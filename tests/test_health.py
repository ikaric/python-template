"""Tests for health check endpoint."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_healthz_returns_ok(client: TestClient) -> None:
    """Test that /healthz returns status ok."""
    response = client.get("/healthz")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data


def test_healthz_response_structure(client: TestClient) -> None:
    """Test that /healthz response has correct structure."""
    response = client.get("/healthz")

    assert response.status_code == 200
    data = response.json()
    assert set(data.keys()) == {"status", "version"}


def test_responses_carry_request_id(client: TestClient) -> None:
    """Test that every response gets an X-Request-ID header."""
    response = client.get("/healthz")

    assert response.headers.get("X-Request-ID")


def test_client_request_id_is_honored(client: TestClient) -> None:
    """Test that a client-supplied X-Request-ID is echoed back."""
    response = client.get("/healthz", headers={"X-Request-ID": "trace-me-123"})

    assert response.headers["X-Request-ID"] == "trace-me-123"
