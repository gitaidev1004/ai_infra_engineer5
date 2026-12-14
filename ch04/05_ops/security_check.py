"""클러스터 보안 설정을 점검해 결과를 표로 출력한다."""
import json, subprocess, sys, unicodedata
from dataclasses import dataclass
from datetime import date, datetime

ROTATE_DAYS = 90          # Secret 교체 주기


@dataclass
class Result:
    """점검 한 건: 항목, 기준, 실제, 통과 여부."""
    item: str
    standard: str
    actual: str
    passed: bool


def kubectl(*args: str) -> dict:
    """kubectl 을 실행해 JSON 결과를 돌려준다."""
    out = subprocess.run(["kubectl", *args, "-o", "json"],
                         capture_output=True, text=True, encoding="utf-8")
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return json.loads(out.stdout)


def check_pods(ns: str) -> list[Result]:
    """파드마다 네 가지 보안 설정을 확인한다."""
    out = []
    for pod in kubectl("get", "pods", "-n", ns).get("items", []):
        spec = pod["spec"]
        psc = spec.get("securityContext", {})
        for c in spec.get("containers", []):
            sc = c.get("securityContext", {})
            tag = pod["metadata"]["name"] + "/" + c["name"]
            drop = sc.get("capabilities", {}).get("drop", [])
            # 컨테이너 설정이 없으면 파드 설정을 따른다
            for label, want, got, good in [
                ("비루트 실행", "true",
                 sc.get("runAsNonRoot", psc.get("runAsNonRoot")), True),
                ("권한 상승 금지", "false",
                 sc.get("allowPrivilegeEscalation"), False),
                ("루트FS 읽기전용", "true",
                 sc.get("readOnlyRootFilesystem"), True),
            ]:
                out.append(Result(f"{tag} {label}", want, str(got),
                                  got is good))
            out.append(Result(f"{tag} 커널기능 제거", "ALL",
                              ",".join(drop) or "없음", "ALL" in drop))
    return out


def check_rbac(ns: str) -> list[Result]:
    """넓은 권한과 사유 누락을 확인한다."""
    out = []
    for role in kubectl("get", "roles", "-n", ns).get("items", []):
        name = role["metadata"]["name"]
        wide = any("*" in r.get("verbs", []) or "*" in r.get("resources", [])
                   for r in role.get("rules", []))
        note = role["metadata"].get("annotations", {}).get("purpose", "")
        out += [Result(f"Role {name} 범위", "와일드카드 없음",
                       "있음" if wide else "없음", not wide),
                Result(f"Role {name} 사유 기재", "있음",
                       "있음" if note else "없음", bool(note))]
    return out


def check_netpol(ns: str) -> list[Result]:
    """기본 거부 정책이 있는지 확인한다."""
    items = kubectl("get", "networkpolicies", "-n", ns).get("items", [])
    deny = any("deny" in p["metadata"]["name"] for p in items)
    return [Result("NetworkPolicy 개수", "1개 이상", f"{len(items)}개",
                   bool(items)),
            Result("기본 거부 정책", "존재", "있음" if deny else "없음", deny)]


def check_secrets(ns: str) -> list[Result]:
    """Secret 의 교체 기한이 지나지 않았는지 확인한다."""
    out = []
    for s in kubectl("get", "secrets", "-n", ns).get("items", []):
        last = s["metadata"].get("annotations", {}).get("last-rotated")
        if not last:
            continue      # 교체 정책이 없는 Secret 은 건너뛴다
        days = (date.today()
                - datetime.strptime(last, "%Y-%m-%d").date()).days
        out.append(Result("Secret " + s["metadata"]["name"] + " 교체",
                          f"{ROTATE_DAYS}일 이내", f"{days}일 경과",
                          days <= ROTATE_DAYS))
    return out


def pad(text: str, cells: int) -> str:
    """한글은 두 칸을 차지하므로 표시 너비 기준으로 공백을 채운다."""
    w = sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)
    return text + " " * max(1, cells - w)


def report(results: list[Result]) -> int:
    """결과를 표로 출력하고 미흡 건수를 돌려준다."""
    print(pad("점검 항목", 40) + pad("기준", 20) + pad("실제", 14) + "결과")
    print("-" * 78)
    for r in results:
        print(pad(r.item, 40) + pad(r.standard, 20)
              + pad(r.actual, 14) + ("통과" if r.passed else "미흡"))
    bad = [r for r in results if not r.passed]
    print("-" * 78)
    print(f"전체 {len(results)}건, 통과 {len(results) - len(bad)}건, "
          f"미흡 {len(bad)}건")
    for r in bad:
        print(f"  - {r.item}: {r.standard} 이어야 하나 {r.actual}")
    return len(bad)


if __name__ == "__main__":
    ns = sys.argv[1] if len(sys.argv) > 1 else "ai-sec"
    print(f"=== 보안 점검 : {ns} : {date.today()} ===\n")
    try:
        rows = (check_pods(ns) + check_rbac(ns)
                + check_netpol(ns) + check_secrets(ns))
    except (RuntimeError, FileNotFoundError) as exc:
        print(f"클러스터에 연결할 수 없다: {exc}")
        sys.exit(2)
    sys.exit(1 if report(rows) else 0)
