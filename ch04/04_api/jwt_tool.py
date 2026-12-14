"""JWT 발급과 검증 — 표준 라이브러리만으로 구조를 확인한다."""
import base64, hashlib, hmac, json, time

# 운영에서는 환경변수나 Secret 에서 읽는다 (4.5절 참고)
SECRET = "demo-secret-key-change-me"
ISSUER, AUDIENCE = "ai-infra-auth", "ai-chat-api"


def _b64(data: bytes) -> str:
    """패딩(=)을 뺀 URL 안전 base64 로 바꾼다."""
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _unb64(text: str) -> bytes:
    """위의 역변환. 뺀 패딩을 다시 채워 준다."""
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def _sign(message: str, secret: str) -> str:
    """HMAC-SHA256 으로 서명을 만든다. 키를 모르면 같은 값을 못 만든다."""
    mac = hmac.new(secret.encode(), message.encode(), hashlib.sha256)
    return _b64(mac.digest())


def issue(subject: str, scope: str, ttl_sec: int = 900,
          secret: str = SECRET) -> str:
    """토큰을 발급한다. 기본 수명은 15분이다."""
    now = int(time.time())
    payload = {"sub": subject, "iss": ISSUER, "aud": AUDIENCE,
               "iat": now, "exp": now + ttl_sec, "scope": scope}
    # 공백이 섞이면 서명이 달라지므로 압축해서 직렬화한다
    j = lambda d: _b64(json.dumps(d, separators=(",", ":")).encode())
    h, p = j({"alg": "HS256", "typ": "JWT"}), j(payload)
    return h + "." + p + "." + _sign(h + "." + p, secret)


class TokenError(Exception):
    """검증 실패를 알리는 전용 예외."""


def verify(token: str, need_scope: str = "",
           secret: str = SECRET) -> dict:
    """네 가지를 차례로 확인하고 페이로드를 돌려준다."""
    parts = token.split(".")
    if len(parts) != 3:
        raise TokenError("형식 오류: 조각이 3개가 아니다")
    h, p, sig = parts

    # 1) 서명 확인 — 내가 발급한 것인가 (가장 먼저 한다)
    if not hmac.compare_digest(_sign(h + "." + p, secret), sig):
        raise TokenError("서명 불일치: 위조되었거나 키가 다르다")
    payload = json.loads(_unb64(p))

    # 2) 만료 확인   3) 대상 확인   4) 권한 확인
    if int(time.time()) >= int(payload.get("exp", 0)):
        raise TokenError("만료됨: 다시 발급받아야 한다")
    if payload.get("aud") != AUDIENCE:
        raise TokenError("대상 불일치: " + str(payload.get("aud")))
    if need_scope and need_scope not in str(payload.get("scope", "")).split():
        raise TokenError("권한 없음: " + need_scope + " 범위가 필요하다")
    return payload


if __name__ == "__main__":
    token = issue("u-1024", "chat:read chat:write")
    print(f"발급: {token[:48]} ...  (길이 {len(token)}자)")
    data = verify(token, need_scope="chat:write")
    print(f"검증 통과: 주인={data['sub']}  범위={data['scope']}\n")

    print("[실패해야 하는 경우들]")
    for name, run in [
        ("권한 부족", lambda: verify(token, need_scope="admin:metrics")),
        ("서명 위조", lambda: verify(token[:-4] + "AAAA")),
        ("다른 키", lambda: verify(token, secret="wrong-key")),
        ("만료", lambda: verify(issue("u-1", "chat:read", ttl_sec=-1))),
    ]:
        try:
            run()
        except TokenError as e:
            print(f"  {name} 차단됨 — {e}")
