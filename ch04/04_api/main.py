"""보안 기능을 갖춘 AI 채팅 API — 4.4절의 내용을 모두 합쳤다."""
import logging, os, uuid

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from jwt_tool import TokenError, verify
from rate_limit import PLANS, RateLimiter

MAX_INPUT = {"free": 2_000, "pro": 20_000,
             "internal": 50_000, "service": 20_000}
SECRET = os.environ.get("JWT_SECRET", "demo-secret-key-change-me")

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
audit = logging.getLogger("audit")
app, limiter = FastAPI(title="Secure AI API"), RateLimiter()


class ChatRequest(BaseModel):
    """들어오는 요청의 형식을 못 박는다."""
    message: str = Field(min_length=1, max_length=50_000)
    model: str = Field(default="small", pattern="^(small|large)$")


def current_user(authorization: str = Header(default="")) -> dict:
    """Authorization 헤더에서 Bearer 토큰을 읽어 검증한다."""
    if not authorization.startswith("Bearer "):
        raise HTTPException(401, "인증이 필요하다")
    try:
        c = verify(authorization[7:], "chat:write", secret=SECRET)
    except TokenError as exc:
        # 자세한 이유는 로그에만, 사용자에게는 짧게 답한다
        audit.warning("token rejected: %s", exc)
        raise HTTPException(401, "인증 실패") from exc
    return {"sub": c["sub"], "plan": c.get("plan", "free"),
            "scope": c.get("scope", "")}


@app.post("/v1/chat")
def chat(body: ChatRequest, user: dict = Depends(current_user)) -> dict:
    """네 가지 검사를 차례로 통과해야 처리한다."""
    req_id = str(uuid.uuid4())[:8]
    plan = user["plan"] if user["plan"] in PLANS else "free"

    # 1) 입력 길이 제한   2) 모델 사용 권한
    if len(body.message) > MAX_INPUT[plan]:
        raise HTTPException(413, "입력이 너무 길다")
    if body.model == "large" and "model:large" not in user["scope"]:
        raise HTTPException(403, "이 모델을 쓸 권한이 없다")

    # 3) 호출량 제한 — 입력이 길수록 표를 더 쓴다
    ok, wait = limiter.allow(user["sub"], plan,
                             cost=1.0 + len(body.message) / 2_000)
    if not ok:
        audit.info("rate limited: user=%s wait=%.1f", user["sub"], wait)
        return JSONResponse(status_code=429,
                            content={"detail": "요청이 너무 잦다"},
                            headers={"Retry-After": str(int(wait) + 1)})

    # 4) 여기서 실제 모델을 호출한다 (실습에서는 흉내만 낸다)
    answer = f"[{body.model}] 질문 {len(body.message)}자를 받았다."
    # 감사 기록 — 내용이 아니라 사실만 남긴다
    audit.info("chat ok id=%s user=%s plan=%s model=%s len=%d",
               req_id, user["sub"], plan, body.model, len(body.message))
    return {"request_id": req_id, "answer": answer,
            "tokens_left": limiter.remaining(user["sub"])}
