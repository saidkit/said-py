"""Settings: production refuses a weak JWT secret; other environments load it with the default."""

import pytest
from pydantic import ValidationError

from app.config import load_settings
from app.config.settings import DEFAULT_SECRET_KEY


def test_explicit_environment_secret_is_loaded(monkeypatch: pytest.MonkeyPatch) -> None:
    secret = "environment-secret-" + "x" * 32
    monkeypatch.setenv("SECRET_KEY", secret)
    settings = load_settings(environment="production", _env_file=None)
    assert settings.secret_key == secret


def test_development_accepts_default_secret() -> None:
    settings = load_settings(environment="development", _env_file=None)
    assert settings.secret_key == DEFAULT_SECRET_KEY
    assert settings.docs_enabled is True


@pytest.mark.parametrize("secret", [DEFAULT_SECRET_KEY, "short"])
def test_production_refuses_weak_secret(secret: str) -> None:
    with pytest.raises(ValidationError, match="SECRET_KEY"):
        load_settings(environment="production", secret_key=secret, _env_file=None)


def test_production_accepts_strong_secret() -> None:
    settings = load_settings(environment="production", secret_key="a" * 32, _env_file=None)
    assert settings.is_production is True
    assert settings.docs_enabled is False


def test_cors_origins_accepts_comma_separated_string() -> None:
    settings = load_settings(cors_origins="http://a.test, http://b.test", _env_file=None)
    assert settings.cors_origins == ["http://a.test", "http://b.test"]


@pytest.mark.parametrize("environment", ["staging", "production"])
def test_non_development_refuses_placeholder(environment: str) -> None:
    with pytest.raises(ValidationError, match="SECRET_KEY"):
        load_settings(environment=environment, _env_file=None)


def test_cors_origins_accepts_json_list() -> None:
    settings = load_settings(cors_origins='["http://a.test", "http://b.test"]', _env_file=None)
    assert settings.cors_origins == ["http://a.test", "http://b.test"]


def test_algorithm_is_constrained() -> None:
    with pytest.raises(ValidationError):
        load_settings(algorithm="none", _env_file=None)


@pytest.mark.parametrize("field", ["access_token_expire_minutes", "refresh_token_expire_days"])
@pytest.mark.parametrize("value", [0, -1])
def test_nonpositive_token_lifetime_is_rejected(field: str, value: int) -> None:
    with pytest.raises(ValidationError, match=field):
        load_settings(_env_file=None, **{field: value})


def test_refused_secret_is_not_echoed() -> None:
    secret = "short-but-distinctive-secret"
    with pytest.raises(ValidationError) as excinfo:
        load_settings(environment="staging", secret_key=secret, _env_file=None)
    assert secret not in str(excinfo.value)
