# -*- coding: utf-8 -*-
"""배포하는 동안 서비스가 끊긴 시간을 재는 측정기."""
import time, urllib.request, urllib.error

URL = "http://127.0.0.1:8000/healthz"   # 포트 포워딩한 주소
INTERVAL, TOTAL_SEC = 0.5, 120          # 0.5초 간격으로 2분 동안
ok = fail = 0
first = last = None
start = time.time()

while time.time() - start < TOTAL_SEC:
    now = round(time.time() - start, 1)
    try:
        with urllib.request.urlopen(URL, timeout=2.0) as res:
            ok += 1
            good, code = True, res.status
    except urllib.error.HTTPError as e:
        good, code = False, e.code      # 500, 503 등
    except Exception:
        good, code = False, 0           # 연결 자체가 안 된 경우
    if not good:
        fail += 1
        first = now if first is None else first
        last = now
        print("[%6.1fs] 실패  코드=%s" % (now, code))
    time.sleep(INTERVAL)

print("성공 %d회 / 실패 %d회" % (ok, fail))
if fail:
    print("중단 구간 %.1fs ~ %.1fs (약 %.1f초)"
          % (first, last, last - first + INTERVAL))
else:
    print("중단 없음 — 무중단 배포 성공")
