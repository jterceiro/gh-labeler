"""Suggest labeler.yml from repo structure (any language)."""

import os
import subprocess
from pathlib import Path
from typing import Dict, List, Optional

import yaml

from .matcher import PatternMatcher

# Only labels with ≥1 matching file in the repo are suggested.
SUGGESTED_LABEL_GLOBS: Dict[str, List[str]] = {
    # Documentation
    "documentation": [
        "docs/**",
        "documentation/**",
        "**/*.md",
        "**/*.mdx",
        "**/*.rst",
        "**/*.adoc",
    ],
    # Tests
    "tests": [
        "tests/**",
        "test/**",
        "__tests__/**",
        "spec/**",
        "specs/**",
        "e2e/**",
        "**/test_*",
        "**/*_test.*",
        "**/*.test.*",
        "**/*.spec.*",
        "**/*.spec.js",
        "**/*.spec.ts",
        "**/*.spec.tsx",
    ],
    # Languages
    "python": ["**/*.py"],
    "typescript": ["**/*.ts", "**/*.tsx"],
    "javascript": ["**/*.js", "**/*.jsx", "**/*.mjs", "**/*.cjs"],
    "go": ["**/*.go"],
    "rust": ["**/*.rs"],
    "java": ["**/*.java"],
    "kotlin": ["**/*.kt", "**/*.kts"],
    "ruby": ["**/*.rb"],
    "php": ["**/*.php"],
    "csharp": ["**/*.cs"],
    "swift": ["**/*.swift"],
    "scala": ["**/*.scala"],
    # Config / infra
    "config": [
        "**/*.yml",
        "**/*.yaml",
        ".editorconfig",
        ".gitignore",
        "**/.env*",
        "labeler.yml",
        "**/.pre-commit-config.yaml",
    ],
    "ci": [
        ".github/**",
        ".gitlab-ci.yml",
        "Jenkinsfile",
        "**/Makefile",
        "**/Justfile",
    ],
    "docker": ["**/Dockerfile*", "**/.dockerignore", "**/docker-compose*.yml"],
    "terraform": ["**/*.tf", "**/*.tfvars"],
    "sql": ["**/*.sql"],
    # Areas (common dir names)
    "frontend": [
        "frontend/**",
        "web/**",
        "client/**",
        "ui/**",
        "**/*.vue",
        "**/*.svelte",
        "**/*.css",
        "**/*.scss",
        "**/*.less",
    ],
    "backend": ["backend/**", "server/**", "api/**", "services/**", "internal/**"],
    "dependencies": [
        "**/package.json",
        "**/package-lock.json",
        "**/yarn.lock",
        "**/pnpm-lock.yaml",
        "**/requirements*.txt",
        "**/Pipfile*",
        "**/poetry.lock",
        "**/setup.py",
        "**/pyproject.toml",
        "**/go.mod",
        "**/go.sum",
        "**/Cargo.toml",
        "**/Cargo.lock",
    ],
}


def get_repo_files(repo_path: str) -> List[str]:
    """Relative file paths in repo (git ls-files if available, else walk + .gitignore)."""
    root = Path(repo_path).resolve()
    if not root.is_dir():
        return []

    try:
        out = subprocess.run(
            ["git", "ls-files", "--cached"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=30,
        )
        if out.returncode == 0 and out.stdout.strip():
            return [p.strip().replace("\\", "/") for p in out.stdout.strip().split("\n")]
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    paths: List[str] = []
    try:
        import pathspec
    except ImportError:
        pathspec = None

    gitignore = root / ".gitignore"
    spec = None
    if pathspec and gitignore.is_file():
        try:
            with open(gitignore, "r", encoding="utf-8") as f:
                spec = pathspec.PathSpec.from_lines("gitwildmatch", f)
        except Exception:
            pass

    for dirpath, _dirnames, filenames in os.walk(root):
        dir_path = Path(dirpath)
        rel_dir = dir_path.relative_to(root)
        for name in filenames:
            rel_path = (rel_dir / name).as_posix()
            if spec and spec.match_file(rel_path):
                continue
            paths.append(rel_path)
    return paths


def suggest_labeler_config(repo_path: str) -> Dict[str, List[str]]:
    """Label -> globs for labels that have at least one matching file in the repo."""
    files = get_repo_files(repo_path)
    if not files:
        return {}

    suggested: Dict[str, List[str]] = {}
    for label, patterns in SUGGESTED_LABEL_GLOBS.items():
        matcher = PatternMatcher(patterns)
        if matcher.filter_files(files):
            suggested[label] = patterns

    return suggested


def suggest_labeler_yml(repo_path: str, output_path: Optional[str] = None) -> str:
    """Return suggested labeler.yml as YAML string; optionally write to output_path."""
    config = suggest_labeler_config(repo_path)
    content = yaml.dump(
        {k: config[k] for k in sorted(config.keys())},
        default_flow_style=False,
        allow_unicode=True,
        sort_keys=False,
    )
    if output_path:
        Path(output_path).write_text(content, encoding="utf-8")
    return content
