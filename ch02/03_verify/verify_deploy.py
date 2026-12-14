# -*- coding: utf-8 -*-
"""배포 검증 통합 판정기.

  1) rollout이 끝났는가       2) 준비된 파드 수가 맞는가
  3) 재시작한 파드가 없는가   4) API가 올바른 버전으로 응답하는가

사용법: python verify_deploy.py ai-api http://127.0.0.1:8000 1.1 v1
"""
import json, subprocess, sys, urllib.request, urllib.error

TIMEOUT, REPEAT = "300s", 9


def run(cmd):
    """명령을 실행하고 (종료코드, 표준출력)을 돌려준다."""
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, p.stdout.strip()


def get(url):
    """GET 요청을 보내고 (상태코드, 본문딕셔너리)를 돌려준다."""
    try:
        with urllib.request.urlopen(url, timeout=5.0) as res:
            return res.status, json.loads(res.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, {}
    except Exception:
        return 0, {}              # 연결 자체가 안 된 경우


def step_rollout(name):
    code, _ = run(["kubectl", "rollout", "status",
                   "deployment/" + name, "--timeout=" + TIMEOUT])
    print("[1] rollout 완료   : %s" % ("통과" if code == 0 else "실패"))
    return code == 0


def step_replicas(name):
    code, out = run(["kubectl", "get", "deployment", name, "-o", "json"])
    doc = json.loads(out) if code == 0 else {"spec": {}}
    want = doc["spec"].get("replicas", 0)
    got = doc.get("status", {}).get("readyReplicas", 0)
    ok = (want == got and want > 0)
    print("[2] 파드 수 확인   : %s (%s/%s 준비됨)"
          % ("통과" if ok else "실패", got, want))
    return ok


def step_restarts(name):
    code, out = run(["kubectl", "get", "pods",
                     "-l", "app=" + name, "-o", "json"])
    worst = 0
    for pod in (json.loads(out) if code == 0 else {}).get("items", []):
        for cs in pod.get("status", {}).get("containerStatuses", []):
            worst = max(worst, cs.get("restartCount", 0))
    print("[3] 재시작 확인    : %s (최대 %d회)"
          % ("통과" if worst == 0 and code == 0 else "실패", worst))
    return worst == 0 and code == 0


def step_smoke(base, app_ver, model_ver):
    """상태 · 버전 · 추론을 차례로 확인한다."""
    base = base.rstrip("/")
    ok = True
    for path in ("/healthz", "/readyz"):
        code, _ = get(base + path)
        if code != 200:
            print("    %s 실패 (코드 %s)" % (path, code))
            ok = False
    code, body = get(base + "/version")
    if code != 200 or body.get("app") != app_ver \
            or body.get("model") != model_ver:
        print("    버전 불일치 (app=%s model=%s)"
              % (body.get("app"), body.get("model")))
        ok = False
    fails = sum(1 for _ in range(REPEAT)
                if get(base + "/predict")[0] != 200)
    if fails:
        print("    predict %d/%d 실패" % (fails, REPEAT))
        ok = False
    print("[4] 스모크 테스트  : %s" % ("통과" if ok else "실패"))
    return ok


name, base, app_ver, model_ver = sys.argv[1:5]
print("배포 검증 — deployment/%s" % name)
print("=" * 46)
steps = [step_rollout(name), step_replicas(name),
         step_restarts(name), step_smoke(base, app_ver, model_ver)]
print("=" * 46)
if all(steps):
    print("판정: 배포 성공")
    sys.exit(0)
failed = [i + 1 for i, s in enumerate(steps) if not s]
print("판정: 배포 실패 — %s 단계에서 걸렸다" % failed)
print("조치: kubectl rollout undo deployment/%s" % name)
sys.exit(1)
