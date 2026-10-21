"""A `.env` written from `.env.example` loads cleanly (the `make setup` path)."""

from pathlib import Path

from app.config import load_settings

EXAMPLE = Path(__file__).resolve().parents[2] / ".env.example"


def test_env_example_loads(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(EXAMPLE.read_text())
    settings = load_settings(_env_file=env_file)
    assert settings.cors_origins == ["http://localhost:3000", "http://localhost:8000"]
    assert settings.environment == "development"
