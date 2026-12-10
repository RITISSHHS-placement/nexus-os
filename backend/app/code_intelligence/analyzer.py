"""Repository Analyzer — builds machine-readable representation of a codebase."""
import os
from typing import Any


# Language detection by file extension
LANGUAGE_MAP = {
    ".py": "Python", ".js": "JavaScript", ".ts": "TypeScript", ".tsx": "TSX",
    ".jsx": "JSX", ".java": "Java", ".go": "Go", ".rs": "Rust",
    ".rb": "Ruby", ".php": "PHP", ".cs": "C#", ".cpp": "C++",
    ".c": "C", ".h": "C Header", ".swift": "Swift", ".kt": "Kotlin",
    ".scala": "Scala", ".r": "R", ".sql": "SQL", ".sh": "Shell",
    ".yml": "YAML", ".yaml": "YAML", ".json": "JSON", ".toml": "TOML",
    ".xml": "XML", ".html": "HTML", ".css": "CSS", ".scss": "SCSS",
    ".md": "Markdown", ".dockerfile": "Dockerfile", ".tf": "Terraform",
}

FRAMEWORK_INDICATORS = {
    "django": "Django", "flask": "Flask", "fastapi": "FastAPI",
    "express": "Express.js", "next": "Next.js", "react": "React",
    "vue": "Vue.js", "angular": "Angular", "spring": "Spring Boot",
    "rails": "Ruby on Rails", "laravel": "Laravel",
}

INFRA_FILES = {
    "Dockerfile": "docker", "docker-compose.yml": "docker-compose",
    "docker-compose.yaml": "docker-compose",
    "kubernetes/": "kubernetes", "helm/": "helm",
    ".github/workflows/": "github-actions",
    "Jenkinsfile": "jenkins", ".gitlab-ci.yml": "gitlab-ci",
    "terraform/": "terraform", "main.tf": "terraform",
}


class RepoAnalysis:
    def __init__(self):
        self.languages: dict[str, int] = {}  # language -> file count
        self.frameworks: list[str] = []
        self.infrastructure: list[str] = []
        self.file_tree: dict = {}
        self.api_endpoints: list[str] = []
        self.env_vars: list[str] = []
        self.dependencies: dict[str, list[str]] = {}
        self.architecture: dict[str, Any] = {}
        self.entry_points: list[str] = []
        self.readme_content: str = ""


def analyze_repository(file_paths: list[str], file_contents: dict[str, str] = None) -> RepoAnalysis:
    """
    Analyze a repository from its file paths and optional contents.
    Returns a structured analysis.
    """
    analysis = RepoAnalysis()
    file_contents = file_contents or {}

    for path in file_paths:
        _, ext = os.path.splitext(path)
        lang = LANGUAGE_MAP.get(ext.lower())
        if lang:
            analysis.languages[lang] = analysis.languages.get(lang, 0) + 1

        # Infrastructure detection
        for indicator, tech in INFRA_FILES.items():
            if indicator in path:
                if tech not in analysis.infrastructure:
                    analysis.infrastructure.append(tech)

        # Framework detection (from file names)
        basename = os.path.basename(path).lower()
        for keyword, framework in FRAMEWORK_INDICATORS.items():
            if keyword in basename and framework not in analysis.frameworks:
                analysis.frameworks.append(framework)

        # Detect requirements/package files
        if basename in ("requirements.txt", "pyproject.toml", "package.json",
                        "go.mod", "Cargo.toml", "pom.xml", "build.gradle"):
            analysis.dependencies[basename] = []

        # Detect entry points
        if basename in ("main.py", "app.py", "manage.py", "server.py",
                        "index.js", "index.ts", "main.go", "Main.java"):
            analysis.entry_points.append(path)

    # Detect README
    for path in file_paths:
        if os.path.basename(path).lower().startswith("readme"):
            analysis.readme_content = file_contents.get(path, "")[:5000]
            break

    # Build architecture summary
    analysis.architecture = {
        "languages": analysis.languages,
        "frameworks": analysis.frameworks,
        "infrastructure": analysis.infrastructure,
        "entry_points": analysis.entry_points,
        "file_count": len(file_paths),
        "has_docker": "docker" in analysis.infrastructure,
        "has_kubernetes": "kubernetes" in analysis.infrastructure,
        "has_ci_cd": "github-actions" in analysis.infrastructure,
    }

    return analysis
