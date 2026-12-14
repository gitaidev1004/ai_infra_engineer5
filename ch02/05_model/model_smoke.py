# -*- coding: utf-8 -*-
"""모델 배포용 스모크 테스트.

정답을 미리 아는 표본(골든 셋)으로 정답률과 응답 시간을 확인한다.
사용법: python model_smoke.py http://127.0.0.1:8000
"""
import json, sys, time, urllib.request

MIN_ACCURACY = 0.85        # 골든 셋 정답률 하한
MAX_P95_MS = 500.0         # p95 응답 시간 상한(ms)

# (입력 이름, 기대하는 라벨) — 실제로는 파일에서 읽는다
GOLDEN = [("cat_01.jpg", "cat"), ("cat_02.jpg", "cat"),
          ("dog_01.jpg", "dog"), ("dog_02.jpg", "dog"),
          ("bird_01.jpg", "bird"), ("bird_02.jpg", "bird"),
          ("cat_03.jpg", "cat"), ("dog_03.jpg", "dog")]

def ask(base, name):
    """추론 API를 한 번 호출하고 (라벨, 걸린ms)를 돌려준다."""
    began = time.time()
    try:
        url = base + "/predict?input=" + name
        with urllib.request.urlopen(url, timeout=10.0) as res:
            body = json.loads(res.read().decode("utf-8"))
            return body.get("label"), (time.time() - began) * 1000
    except Exception:
        return None, (time.time() - began) * 1000

base = sys.argv[1].rstrip("/")
hits, misses, latencies = 0, [], []
for name, expected in GOLDEN:
    got, ms = ask(base, name)
    latencies.append(ms)
    if got == expected:
        hits += 1
    else:
        misses.append((name, expected, got))

# p95 = 정렬한 값에서 95% 지점의 값
accuracy = hits / float(len(GOLDEN))
p95 = sorted(latencies)[int(round(0.95 * (len(latencies) - 1)))]
print("골든 셋 %d건 중 %d건 정답 (정답률 %.1f%%)"
      % (len(GOLDEN), hits, accuracy * 100))
print("p95 응답 시간 %.1fms" % p95)
for name, expected, got in misses:
    print("  틀림: %s  기대=%s  실제=%s" % (name, expected, got))

ok = True
if accuracy < MIN_ACCURACY:
    print("정답률이 기준 %.0f%% 에 못 미친다" % (MIN_ACCURACY * 100))
    ok = False
if p95 > MAX_P95_MS:
    print("p95가 기준 %.0fms 를 넘는다" % MAX_P95_MS)
    ok = False
print("-" * 44)
print("모델 검증 통과" if ok else "모델 검증 실패 — 이전 모델로 되돌린다")
sys.exit(0 if ok else 1)
