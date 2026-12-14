"""쿠버네티스 자동 복구 실행기 — 조치를 실행하고 결과를 확인한다."""
import json, subprocess
NAMESPACE, VERIFY_TIMEOUT = "ai-serving", 90
def kubectl(args, timeout=60):
    """kubectl 을 실행하고 (성공여부, 출력) 을 돌려준다."""
    try:
        out = subprocess.run(["kubectl"] + args + ["-n", NAMESPACE],
                             capture_output=True, text=True,
                             encoding="utf-8", timeout=timeout)
    except Exception as err:
        return False, str(err)[:120]
    if out.returncode != 0:
        return False, out.stderr.strip()[:200]
    return True, out.stdout.strip()
def field(name, path, default=0):
    """Deployment 의 한 필드를 정수로 읽는다."""
    ok, text = kubectl(["get", "deployment", name, "-o", "json"])
    if not ok:
        return default
    node = json.loads(text)
    for key in path:
        node = node.get(key, {}) if isinstance(node, dict) else {}
    return node if isinstance(node, int) else default
class Executor:
    def execute(self, spec, dry_run=True):
        kind = spec.get("kind", "notify_human")
        if kind == "notify_human":
            return {"status": "escalated",
                    "message": "자동 조치 대상이 아니다. 사람이 확인한다."}
        if dry_run:
            return {"status": "dry-run", "message": f"{kind} 실행 예정"}
        target = spec["target"]
        if kind == "scale":
            now = field(target.split("/")[-1], ["spec", "replicas"], 0)
            want = min(now + int(spec.get("step", 1)),
                       int(spec.get("max_replicas", 4)))  # 무한 증설 방지
            if want <= now:
                return {"status": "skipped", "message": f"이미 최대 {now}개"}
            ok, msg = kubectl(["scale", target, f"--replicas={want}"])
            what = f"증설 {now} -> {want}"
        elif kind in ("rollout_restart", "rollout_undo"):
            verb = "restart" if kind == "rollout_restart" else "undo"
            ok, msg = kubectl(["rollout", verb, target])
            what = "재시작" if verb == "restart" else "롤백"
        else:
            return {"status": "unknown", "message": f"모르는 조치 {kind}"}
        return self.verify(target, what) if ok else \
            {"status": "failed", "message": msg}
    def verify(self, target, what):
        """롤아웃이 끝나고 가용 복제본이 돌아왔는지 확인한다."""
        ok, _ = kubectl(["rollout", "status", target,
                         f"--timeout={VERIFY_TIMEOUT}s"],
                        timeout=VERIFY_TIMEOUT + 15)
        avail = field(target.split("/")[-1],
                      ["status", "availableReplicas"], 0)
        if ok and avail >= 1:
            return {"status": "recovered",
                    "message": f"{what} 성공, 가용 {avail}개"}
        return {"status": "failed", "message": f"{what} 후에도 회복 안 됨"}
if __name__ == "__main__":
    exe = Executor()
    demo = {"kind": "scale", "target": "deployment/vision-api",
            "step": 1, "max_replicas": 4}
    print(exe.execute(demo, dry_run=True))
    print(exe.execute({"kind": "notify_human"}, dry_run=False))
