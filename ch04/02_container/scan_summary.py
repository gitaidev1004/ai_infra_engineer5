"""Trivy JSON 결과를 읽어 요약하고 기준 초과 여부를 판정한다."""
import json, sys
from collections import Counter
from pathlib import Path

BLOCK = {"CRITICAL": 0, "HIGH": 3}     # 배포를 막을 기준
ORDER = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN"]


def load(path: Path) -> list[dict]:
    """결과 파일에서 취약점 목록만 평평하게 뽑아낸다."""
    data = json.loads(path.read_text(encoding="utf-8"))
    found = []
    for result in data.get("Results", []):
        # 취약점이 없으면 null 이 오므로 or [] 로 막아 둔다
        for v in result.get("Vulnerabilities", []) or []:
            found.append({"id": v.get("VulnerabilityID", ""),
                          "pkg": v.get("PkgName", ""),
                          "severity": v.get("Severity", "UNKNOWN"),
                          "fixed": v.get("FixedVersion", "")})
    return found


def main() -> int:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "trivy.json")
    if not path.exists():
        print(f"결과 파일이 없다: {path}")
        return 2
    found = load(path)
    counts = Counter(v["severity"] for v in found)
    print("[등급별 집계]")
    for level in ORDER:
        print(f"  {level:<9}{counts.get(level, 0):>4}건")

    fixable = [v for v in found if v["fixed"]]
    print(f"\n[바로 고칠 수 있는 것] {len(fixable)}건")
    for v in fixable[:5]:
        print(f"  {v['pkg']:<14}{v['id']:<18}-> {v['fixed']}")

    # 기준을 넘는 등급이 있으면 0 이 아닌 값으로 끝난다 → CI 가 멈춘다
    bad = [f"{lv} {counts[lv]}건 (허용 {n}건)"
           for lv, n in BLOCK.items() if counts.get(lv, 0) > n]
    print("\n[판정] " + ("통과" if not bad else "차단: " + ", ".join(bad)))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
