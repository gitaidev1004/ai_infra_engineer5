"""AIOps 본체 — 수집 · 탐지 · 알림 · 조치 · 기록을 주기적으로 반복한다."""
import argparse, json, os, sys, time, urllib.request
import yaml
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collector import Collector          # noqa: E402
from confirm import Confirmer            # noqa: E402
from detector import detect              # noqa: E402
from history import Store                # noqa: E402
from recovery import Executor            # noqa: E402
CONFIG = "ch06/04_aiops/config/scenarios.yaml"
RELAY = os.getenv("RELAY_URL", "http://localhost:8090/alert")
def notify(event):
    """중계기로 알림을 보낸다. 실패해도 본체는 계속 돈다."""
    body = json.dumps(event, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        RELAY, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5):
            return True
    except Exception:
        return False
def run_once(cfg, col, conf, exe, store, dry_run=True):
    """수집 · 판정 · 확정 · 알림 · 조치 · 기록을 한 번 돈다."""
    values, fired = col.collect(cfg["scenarios"]), 0
    for sc in cfg["scenarios"]:
        code = sc["code"]
        series = col.get(code)
        if series is None or not series.ready(10):
            continue      # 표본이 모이는 동안은 조용히
        out = detect(series.last(), series.recent(30),
                     sc["compare"], sc["threshold"])
        conf.feed(code, out["anomaly"])
        cooling, _ = conf.in_cooldown(code)
        if not conf.confirmed(code) or cooling:
            continue      # 연속 3회가 아니거나 쿨다운 중이면 쉰다
        print(f"  {code} {sc['name']} 확정 (동의 {out['agree']})")
        ticket = store.open_incident(code, sc["name"], sc["severity"],
                                     out["value"], ",".join(out["agree"]))
        res = exe.execute(cfg["actions"].get(sc["action"], {}), dry_run)
        notify({"service": "vision-api", "severity": sc["severity"],
                "code": code, "summary": sc["name"],
                "action": f"{sc['action']} ({res['status']})"})
        store.close_incident(ticket, sc["action"], res["status"],
                             res["message"])
        conf.mark_action(code)
        fired += 1
    return values, fired
def main():
    ap = argparse.ArgumentParser(description="AIOps 자동 복구 본체")
    ap.add_argument("--interval", type=int, default=60)
    ap.add_argument("--rounds", type=int, default=0, help="0 이면 무한")
    ap.add_argument("--apply", action="store_true",
                    help="붙이면 실제로 조치한다 (기본은 연습 모드)")
    a = ap.parse_args()
    with open(CONFIG, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    d = cfg.get("defaults", {})
    col, exe, store = Collector(), Executor(), Store()
    conf = Confirmer(d.get("confirm_count", 3), d.get("cooldown_sec", 600))
    print("AIOps 시작 — 모드 " + ("실행" if a.apply else "연습(dry-run)"))
    n = 0
    try:
        while a.rounds == 0 or n < a.rounds:
            n += 1
            values, fired = run_once(cfg, col, conf, exe, store, not a.apply)
            shown = " ".join(f"{k}={v:.2f}" for k, v in values.items())
            print(f"[{time.strftime('%H:%M:%S')}] #{n} {shown} / 조치 {fired}건")
            time.sleep(a.interval)
    except KeyboardInterrupt:
        print("사용자 중지")
    finally:
        store.close()    # 멈추더라도 마지막 이력을 저장한다
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
