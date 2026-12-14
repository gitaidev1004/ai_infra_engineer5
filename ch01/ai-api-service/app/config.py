"""환경변수에서 설정 값을 읽어 오는 모듈."""
import os


class Settings:
    """서비스 설정. 값은 모두 환경변수에서 가져온다."""

    def __init__(self) -> None:
        self.env = os.getenv("APP_ENV", "dev")
        self.model_name = os.getenv("MODEL_NAME", "demo-small")
        self.model_version = os.getenv("MODEL_VERSION", "1.0.0")
        self.max_prompt_len = int(os.getenv("MAX_PROMPT_LEN", "500"))
        self.api_key = os.getenv("AI_API_KEY", "")

    def is_production(self) -> bool:
        """운영 환경이면 True를 돌려준다."""
        return self.env == "prod"

    def summary(self) -> dict:
        """화면에 보여 줄 설정 요약. 비밀 값은 넣지 않는다."""
        return {
            "env": self.env,
            "model": self.model_name,
            "version": self.model_version,
            "max_prompt_len": self.max_prompt_len,
            "api_key_set": bool(self.api_key),
        }


def load_settings() -> Settings:
    """설정 객체를 새로 만들어 돌려준다."""
    return Settings()
