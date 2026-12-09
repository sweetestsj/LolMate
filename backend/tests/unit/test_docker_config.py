"""Unit tests for Docker / Docker Compose packaging invariants."""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]


def test_compose_and_dockerfile_exist_with_expected_defaults() -> None:
    compose_path = REPO_ROOT / "compose.yaml"
    dockerfile_path = REPO_ROOT / "Dockerfile"
    dockerignore_path = REPO_ROOT / ".dockerignore"

    assert compose_path.is_file()
    assert dockerfile_path.is_file()
    assert dockerignore_path.is_file()

    compose_text = compose_path.read_text(encoding="utf-8")
    assert "${LOLMATE_PORT:-8765}:8765" in compose_text
    assert "required: false" in compose_text

    dockerfile_text = dockerfile_path.read_text(encoding="utf-8")
    assert "FROM node:22-alpine" in dockerfile_text
    assert "FROM python:3.12-slim" in dockerfile_text
    assert "USER lolmate" in dockerfile_text
    assert "HEALTHCHECK" in dockerfile_text
    assert "/api/health" in dockerfile_text
