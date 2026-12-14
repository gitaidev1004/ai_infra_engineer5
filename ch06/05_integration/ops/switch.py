"""Blue/Green 전환과 되돌리기 — 확인 단계를 포함한다."""
import argparse, json, subprocess, sys, time, urllib.request
NS, SERVICE = "ai-serving", "sentiment-svc"
def kubectl(args):
    try:
        out = subprocess.run(["kubectl"] + args + ["-n", NS],
                             capture_output=True, text=True,
                             encoding="utf-8", timeout=60)
    except Exception as err:
        return False, str(err)[:120]
    if out.returncode != 0:
        return False, out.stderr.strip()[:200]
    return True, out.stdout.strip()
def current_version():
    """지금 이용자 요청이 가는 쪽을 읽는다."""
    ok, text = kubectl(["get", "svc", SERVICE, "-o", "json"])
    return json.loads(text)["spec"]["selector"].get("version") if ok else None
def ready_count(version):
    """해당 쪽에서 요청을 받을 수 있는 파드 수를 센다."""
    ok, text = kubectl(["get", "pods", "-l",
                        f"app=sentiment-api,version={version}", "-o", "json"])
    if not ok:
        return 0
    return sum(any(c["type"] == "Ready" and c["status"] == "True"
                   for c in p.get("status", {}).get("conditions", []))
               for p in json.loads(text).get("items", []))
def smoke_test(host, tries=5):
    """전환 전에 새 판이 제대로 답하는지 몇 번 불러 본다."""
    good = 0
    for _ in range(tries):
        try:
            with urllib.request.urlopen(f"{host}/health", timeout=3) as r:
                good += (r.status == 200)
        except Exception:
            pass
        time.sleep(0.5)
    return good, tries
def set_version(version):
    patch = json.dumps({"spec": {"selector": {
        "app": "sentiment-api", "version": version}}})
    return kubectl(["patch", "svc", SERVICE, "-p", patch])
def switch(to_version, preview=None, min_ready=2):
    """준비 상태와 미리보기 점검을 통과해야 selector 를 바꾼다."""
    now, ready = current_version(), ready_count(to_version)
    print(f"현재 {now} / {to_version} 쪽 준비된 파드 {ready}개")
    if now == to_version or ready < min_ready:
        print("전환하지 않는다.")
        return 1
    if preview:
        good, total = smoke_test(preview)
        print(f"미리보기 점검 {good}/{total} 성공")
        if good < total:
            return 1
    ok, msg = set_version(to_version)
    print(f"전환 완료 : {now} -> {to_version}" if ok else f"실패: {msg}")
    return 0 if ok else 1
def rollback():
    """지금과 반대쪽으로 즉시 되돌린다. 확인은 최소한만 한다."""
    now = current_version()
    back = "blue" if now == "green" else "green"
    if ready_count(back) == 0:
        print(f"되돌릴 {back} 쪽에 파드가 없다. 수동 조치가 필요하다.")
        return 1
    ok, msg = set_version(back)
    print(f"되돌리기 {now} -> {back} : " + ("성공" if ok else f"실패 {msg}"))
    return 0 if ok else 1
if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Blue/Green 전환 도구")
    ap.add_argument("command", choices=["status", "switch", "rollback"])
    ap.add_argument("--to", default="green")
    ap.add_argument("--preview", default=None)
    a = ap.parse_args()
    if a.command == "status":
        print(f"현재 {current_version()} / blue {ready_count('blue')}개 "
              f"/ green {ready_count('green')}개")
        sys.exit(0)
    sys.exit(switch(a.to, a.preview) if a.command == "switch" else rollback())
