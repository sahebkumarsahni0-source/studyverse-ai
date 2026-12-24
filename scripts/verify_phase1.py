"""Executable verification suite for STUDYVERSE AI Phase 1: Project Foundation."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_DIRS = [
    "backend",
    "backend/requirements",
    "web",
    "android",
    "docs",
    "docker",
    "scripts",
    "tests/phase1",
    "env",
    "assets",
]

REQUIRED_FILES = [
    "README.md",
    ".gitignore",
    "docker/docker-compose.yml",
    "env/.env.backend.example",
    "env/.env.web.example",
    "env/.env.docker.example",
    "backend/PYTHON_VERSION.txt",
    "backend/requirements/base.txt",
    "backend/requirements/dev.txt",
    "web/.nvmrc",
    "web/package.json",
    "scripts/setup_windows.ps1",
]

SECRET_PATTERNS = [
    re.compile(r"rzp_live_[A-Za-z0-9]+"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AIza[0-9A-Za-z\-_]{35}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]


def check_directories() -> None:
    missing = [d for d in REQUIRED_DIRS if not (ROOT / d).is_dir()]
    if missing:
        raise AssertionError(f"Missing required directories: {missing}")


def check_files() -> None:
    missing = [f for f in REQUIRED_FILES if not (ROOT / f).is_file()]
    if missing:
        raise AssertionError(f"Missing required files: {missing}")


def check_env_examples_no_secrets() -> None:
    for env_file in (ROOT / "env").glob("*.example"):
        content = env_file.read_text(encoding="utf-8")
        for pat in SECRET_PATTERNS:
            if pat.search(content):
                raise AssertionError(f"Potential secret detected in {env_file}")


def check_docker_compose_structure() -> None:
    compose = (ROOT / "docker/docker-compose.yml").read_text(encoding="utf-8")
    for required in ("services:", "postgres:", "redis:", "minio:", "pgvector/pgvector"):
        if required not in compose:
            raise AssertionError(f"docker-compose.yml missing '{required}'")


def check_web_package_json() -> None:
    data = json.loads((ROOT / "web/package.json").read_text(encoding="utf-8"))
    if data.get("private") is not True:
        raise AssertionError("web/package.json must set private=true")


def check_readme_paths() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for ref in (".\\env\\.env.backend.example", ".\\docker\\docker-compose.yml", ".\\scripts\\verify_phase1.py"):
        if ref not in readme:
            raise AssertionError(f"README.md missing reference '{ref}'")


def main() -> int:
    tests = [
        ("directories", check_directories),
        ("required_files", check_files),
        ("env_secret_scan", check_env_examples_no_secrets),
        ("docker_compose_structure", check_docker_compose_structure),
        ("web_package_json", check_web_package_json),
        ("readme_windows_paths", check_readme_paths),
    ]
    passed = 0
    for name, fn in tests:
        fn()
        passed += 1
        print(f"[PASS] {name}")
    print(f"\nPhase 1 verification: {passed}/{len(tests)} passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
