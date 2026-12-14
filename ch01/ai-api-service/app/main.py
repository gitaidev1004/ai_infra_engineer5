"""FastAPI로 만든 AI API 서비스의 진입점."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.config import load_settings
from app.service import PromptError, build_answer, health_status

settings = load_settings()
app = FastAPI(title="AI API Service", version=settings.model_version)


class AskRequest(BaseModel):
    """요청 본문의 형식을 정의한다."""

    prompt: str


@app.get("/healthz")
def healthz() -> dict:
    """배포 검증과 쿠버네티스 상태 점검이 호출하는 주소."""
    return health_status(settings)


@app.get("/config")
def config() -> dict:
    """현재 설정을 확인한다. 비밀 값은 들어 있지 않다."""
    return settings.summary()


@app.post("/ask")
def ask(req: AskRequest) -> dict:
    """질문을 받아 응답을 돌려준다."""
    try:
        return build_answer(req.prompt, settings)
    except PromptError as err:
        raise HTTPException(status_code=400, detail=str(err)) from err
