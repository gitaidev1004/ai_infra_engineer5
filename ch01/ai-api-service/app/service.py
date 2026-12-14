"""AI API 서비스의 핵심 로직. 외부 라이브러리 없이 동작한다."""
from app.config import Settings


class PromptError(ValueError):
    """입력 문장이 규칙에 맞지 않을 때 발생하는 오류."""


def clean_prompt(text: str) -> str:
    """앞뒤 공백을 없애고 줄바꿈을 한 칸 공백으로 바꾼다."""
    if text is None:
        raise PromptError("prompt is None")
    return " ".join(text.split())


def validate_prompt(text: str, settings: Settings) -> str:
    """입력 문장을 검사한다. 통과하면 정리된 문장을 돌려준다."""
    cleaned = clean_prompt(text)
    if not cleaned:
        raise PromptError("prompt is empty")
    if len(cleaned) > settings.max_prompt_len:
        raise PromptError("prompt is too long: %d" % len(cleaned))
    return cleaned


def estimate_tokens(text: str) -> int:
    """글자 수로 토큰 수를 대략 계산한다. 네 글자를 한 토큰으로 본다."""
    cleaned = clean_prompt(text)
    if not cleaned:
        return 0
    return (len(cleaned) + 3) // 4


def build_answer(text: str, settings: Settings) -> dict:
    """검사를 통과한 문장으로 응답 본문을 만든다."""
    prompt = validate_prompt(text, settings)
    return {
        "model": settings.model_name,
        "version": settings.model_version,
        "tokens": estimate_tokens(prompt),
        "answer": "echo: " + prompt,
    }


def health_status(settings: Settings) -> dict:
    """상태 점검 응답을 만든다. 배포 검증에서 이 값을 확인한다."""
    ready = bool(settings.model_name) and settings.max_prompt_len > 0
    return {
        "status": "ok" if ready else "fail",
        "env": settings.env,
        "version": settings.model_version,
    }
