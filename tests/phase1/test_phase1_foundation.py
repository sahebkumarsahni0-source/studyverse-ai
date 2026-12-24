"""Pytest wrapper for STUDYVERSE AI Phase 1 Foundation verification."""
from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "verify_phase1.py"
spec = importlib.util.spec_from_file_location("verify_phase1", SCRIPT)
mod = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(mod)


def test_directories() -> None:
    mod.check_directories()


def test_required_files() -> None:
    mod.check_files()


def test_env_examples_no_secrets() -> None:
    mod.check_env_examples_no_secrets()


def test_docker_compose_structure() -> None:
    mod.check_docker_compose_structure()


def test_web_package_json() -> None:
    mod.check_web_package_json()


def test_readme_windows_paths() -> None:
    mod.check_readme_paths()
