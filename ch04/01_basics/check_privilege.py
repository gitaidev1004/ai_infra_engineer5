"""권한 설계 목록을 읽어 지나치게 넓은 항목을 찾아낸다."""
from dataclasses import dataclass

WIDE_VERBS = {"*", "delete", "deletecollection"}     # 넓은 동작
WIDE_SCOPE = {"cluster", "all"}                      # 넓은 범위
SENSITIVE = {"secrets", "serviceaccounts", "roles"}  # 민감 자원


@dataclass
class Grant:
    """권한 한 줄: 누구에게, 어디까지, 무엇을, 왜."""
    subject: str
    scope: str
    resource: str
    verbs: list[str]
    reason: str = ""


def score(g: Grant) -> tuple[int, list[str]]:
    """위험 점수와 사유를 돌려준다. 높을수록 위험하다."""
    pts, why = 0, []
    if g.scope in WIDE_SCOPE:
        pts += 3; why.append("범위가 클러스터 전체")
    if set(g.verbs) & WIDE_VERBS:
        pts += 2; why.append("삭제 또는 전체 동작 포함")
    if g.resource in SENSITIVE:
        pts += 2; why.append("민감 자원에 접근")
    if not g.reason:
        pts += 1; why.append("필요한 이유가 적혀 있지 않음")
    return pts, why


GRANTS = [Grant("ci-deployer", "cluster", "*", ["*"]),
          Grant("ai-api", "ai-sec", "secrets", ["get"],
                "2026-03-02 모델 키 조회용, 담당 홍길동"),
          Grant("viewer", "ai-sec", "pods", ["get", "list"], "조회용"),
          Grant("cleanup-job", "ai-sec", "pods", ["delete"], "")]

if __name__ == "__main__":
    print(f"{'주체':<14}{'자원':<14}{'점수':>4}  사유")
    print("-" * 70)
    for g in sorted(GRANTS, key=lambda x: -score(x)[0]):
        pts, why = score(g)
        mark = "위험" if pts >= 5 else ("주의" if pts >= 3 else "양호")
        print(f"{g.subject:<14}{g.resource:<14}{pts:>4}  "
              f"[{mark}] " + ", ".join(why or ["특이 사항 없음"]))
