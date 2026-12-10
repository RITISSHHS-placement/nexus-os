"""Code Intelligence tests."""
import pytest
from app.code_intelligence.analyzer import analyze_repository, LANGUAGE_MAP


def test_language_detection():
    analysis = analyze_repository([
        "src/main.py", "src/utils.py", "src/index.ts",
        "src/App.tsx", "README.md",
    ])
    assert analysis.languages["Python"] == 2
    assert analysis.languages["TypeScript"] == 1
    assert analysis.languages["TSX"] == 1


def test_infrastructure_detection():
    analysis = analyze_repository([
        "Dockerfile", "docker-compose.yml", ".github/workflows/ci.yml",
        "kubernetes/deployment.yaml", "README.md",
    ])
    assert "docker" in analysis.infrastructure
    assert "docker-compose" in analysis.infrastructure
    assert "github-actions" in analysis.infrastructure
    assert "kubernetes" in analysis.infrastructure


def test_entry_point_detection():
    analysis = analyze_repository([
        "src/main.py", "src/app.py", "server.js", "main.go",
    ])
    assert "src/main.py" in analysis.entry_points
    assert "src/app.py" in analysis.entry_points


def test_dependency_detection():
    analysis = analyze_repository([
        "requirements.txt", "package.json", "go.mod",
    ])
    assert "requirements.txt" in analysis.dependencies
    assert "package.json" in analysis.dependencies


def test_architecture_summary():
    analysis = analyze_repository([
        "src/main.py", "Dockerfile", "docker-compose.yml",
    ])
    assert "languages" in analysis.architecture
    assert analysis.architecture["has_docker"] is True
