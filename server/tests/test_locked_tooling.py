"""A stale candidate must fail verification, never silently rewrite its lock."""

import os
import shutil
import subprocess
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_development_dependencies_are_not_package_extras() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())
    assert "dev" in project["dependency-groups"]
    assert "dev" not in project["project"].get("optional-dependencies", {})


@pytest.mark.parametrize(
    "command", ["setup", "format-check", "lint", "typecheck", "test", "openapi"]
)
def test_stale_lock_refused_without_mutation(tmp_path: Path, command: str) -> None:
    for name in (
        "pyproject.toml",
        "uv.lock",
        "README.md",
        "Makefile",
        ".env.example",
        ".python-version",
    ):
        shutil.copy2(ROOT / name, tmp_path / name)
    shutil.copytree(ROOT / "src", tmp_path / "src", ignore=shutil.ignore_patterns("__pycache__"))
    project = tmp_path / "pyproject.toml"
    project.write_text(project.read_text().replace('version = "0.1.0"', 'version = "0.1.99"', 1))
    before = (tmp_path / "uv.lock").read_bytes()
    env = {**os.environ, "UV_OFFLINE": "1"}
    env.pop("VIRTUAL_ENV", None)
    env.pop("UV_PROJECT_ENVIRONMENT", None)
    result = subprocess.run(
        ["make", command], cwd=tmp_path, env=env, capture_output=True, text=True, timeout=60
    )
    assert result.returncode != 0, result.stdout + result.stderr
    assert (tmp_path / "uv.lock").read_bytes() == before
    assert "locked" in result.stderr.lower(), result.stderr
