# -*- coding: utf-8 -*-
"""A군(현재 모델)과 B군(새 모델)의 지표를 비교해 승격 여부를 제안한다.

  python ab_compare.py a.json b.json
  python ab_compare.py --demo        (예시 값으로 동작 확인)
"""
import json, sys

# (키, 보기이름, 클수록좋은가, 허용 악화 비율)
METRICS = [("accuracy",   "정확도",   True,  0.00),
           ("p95_ms",     "p95 지연", False, 0.20),
           ("error_rate", "오류율",   False, 0.10),
           ("memory_mi",  "메모리",   False, 0.50)]
MIN_SAMPLES = 100

DEMO_A = {"accuracy": 0.912, "p95_ms": 180, "error_rate": 0.003,
          "memory_mi": 1126, "samples": 800}
DEMO_B = {"accuracy": 0.938, "p95_ms": 320, "error_rate": 0.004,
          "memory_mi": 2458, "samples": 200}

def judge(key, label, higher_better, tolerance, a, b):
    """지표 하나를 비교해 (표시줄, 기준을 넘었는가)를 돌려준다."""
    va, vb = a.get(key), b.get(key)
    ratio = (vb / float(va)) if va else 1.0
    if higher_better:
        better, limit_ok = vb > va, vb >= va * (1.0 - tolerance)
    else:
        better, limit_ok = vb < va, vb <= va * (1.0 + tolerance)
    verdict = "B 우세" if better else ("허용 범위" if limit_ok else "기준 초과")
    return ("%-10s %12.4g %12.4g   %5.2f배  %s"
            % (label, va, vb, ratio, verdict), not limit_ok)

def compare(a, b):
    print("%-10s %12s %12s   %7s  %s"
          % ("지표", "A군(현재)", "B군(신규)", "배율", "판정"))
    print("-" * 62)
    blockers = 0
    for key, label, higher, tol in METRICS:
        line, bad = judge(key, label, higher, tol, a, b)
        print(line)
        blockers += 1 if bad else 0
    print("-" * 62)

    nb = b.get("samples", 0)
    if nb < MIN_SAMPLES:
        print("표본이 %d건뿐이다 — %d건 이상 모은 뒤 판단한다" % (nb, MIN_SAMPLES))
        return 2
    if blockers:
        print("기준을 초과한 지표가 %d개다 — 승격하지 않는다" % blockers)
        return 1
    print("모든 지표가 허용 범위다 — 카나리 비율을 올려도 좋다")
    return 0

if sys.argv[1:2] == ["--demo"]:
    sys.exit(compare(DEMO_A, DEMO_B))
with open(sys.argv[1], encoding="utf-8") as fa:
    with open(sys.argv[2], encoding="utf-8") as fb:
        sys.exit(compare(json.load(fa), json.load(fb)))
