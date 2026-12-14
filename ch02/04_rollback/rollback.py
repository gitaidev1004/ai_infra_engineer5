# -*- coding: utf-8 -*-
"""장애 시 롤백 자동화 스크립트.

  1) 현재 이미지와 이력 기록  2) 되돌리기
  3) 교체 완료 대기           4) 결과 확인

사용법: python rollback.py ai-api [--to 3]
"""
import json, subprocess, sys, time

IMG = "{.spec.template.spec.containers[0].image}"


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def current_image(name):
    code, out, _ = run(["kubectl", "get", "deployment", name,
                        "-o", "jsonpath=" + IMG])
    return out if code == 0 else "(알 수 없음)"


def check_pods(name):
    """모든 파드가 준비되었고 재시작이 없는지 본다."""
    code, out, _ = run(["kubectl", "get", "pods",
                        "-l", "app=" + name, "-o", "json"])
    total = ready = restarts = 0
    for pod in (json.loads(out) if code == 0 else {}).get("items", []):
        total += 1
        st = pod.get("status", {}).get("containerStatuses", [])
        if st and all(x.get("ready") for x in st):
            ready += 1
        restarts += sum(x.get("restartCount", 0) for x in st)
    print("  파드 %d개 중 %d개 준비됨, 재시작 합계 %d회"
          % (total, ready, restarts))
    return total > 0 and total == ready and restarts == 0


name = sys.argv[1]
target = sys.argv[sys.argv.index("--to") + 1] if "--to" in sys.argv else None
began = time.time()

print("[1/4] 현재 상태를 기록한다")
print("  현재 이미지: %s" % current_image(name))
code, out, _ = run(["kubectl", "rollout", "history", "deployment/" + name])
for line in out.splitlines():
    print("  " + line)

print("[2/4] 롤백을 실행한다")
cmd = ["kubectl", "rollout", "undo", "deployment/" + name]
if target:
    cmd.append("--to-revision=" + str(target))
code, out, err = run(cmd)
print("  " + (out or err))
if code != 0:
    print("롤백 명령이 실패했다 — 사람이 개입해야 한다")
    sys.exit(1)

print("[3/4] 교체가 끝나기를 기다린다")
code, out, err = run(["kubectl", "rollout", "status",
                      "deployment/" + name, "--timeout=300s"])
print("  " + (out.splitlines()[-1] if out else err))
if code != 0:
    print("롤백한 버전도 뜨지 못했다 — 이미지 존재를 확인한다")
    sys.exit(1)

print("[4/4] 결과를 확인한다")
ok = check_pods(name)
print("  되돌린 이미지: %s" % current_image(name))
if ok:
    print("롤백 완료 — %.1f초 걸렸다" % (time.time() - began))
    sys.exit(0)
print("롤백은 됐지만 파드 상태가 이상하다 — 로그를 확인한다")
sys.exit(1)
