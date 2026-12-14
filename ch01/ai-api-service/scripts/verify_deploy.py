"""배포가 끝난 뒤 서비스가 정상인지 확인하는 검증 스크립트."""
import json
import sys
import time
import urllib.error
import urllib.request

TIMEOUT = 5          # 한 번 요청할 때 기다릴 최대 초
RETRY = 10           # 다시 시도할 횟수
INTERVAL = 3         # 다시 시도하기 전에 쉬는 초


def fetch(url: str) -> dict:
    """주소에 GET 요청을 보내고 JSON 응답을 사전으로 돌려준다."""
    req = urllib.request.Request(url, headers={"User-Agent": "deploy-check"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
        if res.status != 200:
            raise RuntimeError("status %d" % res.status)
        return json.loads(res.read().decode("utf-8"))


def wait_for_health(base: str) -> dict:
    """상태 점검 주소가 응답할 때까지 정해진 횟수만큼 다시 시도한다."""
    url = base.rstrip("/") + "/healthz"
    last = None
    for attempt in range(1, RETRY + 1):
        try:
            body = fetch(url)
            print("[%d/%d] 응답 도착: %s" % (attempt, RETRY, body))
            return body
        except (urllib.error.URLError, OSError, RuntimeError) as err:
            last = err
            print("[%d/%d] 아직 준비되지 않음: %s" % (attempt, RETRY, err))
            time.sleep(INTERVAL)
    raise SystemExit("상태 점검 실패: %s" % last)


def check(body: dict, expect_version: str = "") -> None:
    """응답 내용이 기대한 값과 같은지 확인한다."""
    if body.get("status") != "ok":
        raise SystemExit("status 값이 ok가 아니다: %s" % body.get("status"))
    if expect_version and body.get("version") != expect_version:
        raise SystemExit("버전이 다르다: %s" % body.get("version"))
    print("검증 통과 — 버전 %s, 환경 %s" % (body.get("version"), body.get("env")))


def main() -> None:
    """명령행 인자로 받은 주소를 검증한다."""
    if len(sys.argv) < 2:
        raise SystemExit("사용법: python verify_deploy.py <주소> [기대버전]")
    base = sys.argv[1]
    expect = sys.argv[2] if len(sys.argv) > 2 else ""
    body = wait_for_health(base)
    check(body, expect)


if __name__ == "__main__":
    main()
