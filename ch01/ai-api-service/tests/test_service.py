"""app/service.py의 동작을 확인하는 자동 시험."""
import pytest

from app.config import Settings
from app.service import (
    PromptError,
    build_answer,
    clean_prompt,
    estimate_tokens,
    health_status,
    validate_prompt,
)


@pytest.fixture
def settings() -> Settings:
    """시험용 설정 객체를 만들어 준다."""
    return Settings()


def test_clean_prompt_removes_extra_space():
    assert clean_prompt("  안녕\n  하세요  ") == "안녕 하세요"


def test_validate_prompt_rejects_empty(settings):
    with pytest.raises(PromptError):
        validate_prompt("    ", settings)


def test_validate_prompt_rejects_too_long(settings):
    long_text = "가" * (settings.max_prompt_len + 1)
    with pytest.raises(PromptError):
        validate_prompt(long_text, settings)


@pytest.mark.parametrize(
    "text, expected",
    [("abcd", 1), ("abcde", 2), ("", 0), ("12345678", 2)],
)
def test_estimate_tokens(text, expected):
    assert estimate_tokens(text) == expected


def test_build_answer_has_all_keys(settings):
    body = build_answer("날씨 알려 줘", settings)
    assert set(body) == {"model", "version", "tokens", "answer"}
    assert body["answer"].startswith("echo: ")


def test_health_status_is_ok(settings):
    assert health_status(settings)["status"] == "ok"
