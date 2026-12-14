"""app/config.py의 환경변수 처리를 확인하는 자동 시험."""
from app.config import load_settings


def test_default_env_is_dev(monkeypatch):
    monkeypatch.delenv("APP_ENV", raising=False)
    assert load_settings().env == "dev"


def test_env_can_be_overridden(monkeypatch):
    monkeypatch.setenv("APP_ENV", "prod")
    settings = load_settings()
    assert settings.env == "prod"
    assert settings.is_production() is True


def test_summary_hides_api_key(monkeypatch):
    monkeypatch.setenv("AI_API_KEY", "super-secret-value")
    summary = load_settings().summary()
    assert summary["api_key_set"] is True
    assert "super-secret-value" not in str(summary)
