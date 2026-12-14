"""토큰 버킷 방식의 호출량 제한 — 사용자별로 양동이를 하나씩 둔다."""
import threading, time
from dataclasses import dataclass, field

# 등급별 설정 (rpm = 분당 호출, burst = 양동이 크기)
PLANS = {"free":     {"rpm": 10,  "burst": 5},
         "pro":      {"rpm": 60,  "burst": 20},
         "internal": {"rpm": 300, "burst": 60},
         "service":  {"rpm": 600, "burst": 100}}


@dataclass
class Bucket:
    """한 사용자의 양동이."""
    capacity: float            # 최대 보관 개수
    refill_per_sec: float      # 초당 채우는 개수
    tokens: float = 0.0
    updated: float = field(default_factory=time.monotonic)

    def __post_init__(self) -> None:
        self.tokens = self.capacity   # 처음에는 가득 찬 상태


class RateLimiter:
    """사용자별 양동이를 관리하고 통과 여부를 판정한다."""

    def __init__(self) -> None:
        self._buckets: dict[str, Bucket] = {}
        self._lock = threading.Lock()   # 동시 요청에도 안전하게

    def allow(self, key: str, plan: str = "free",
              cost: float = 1.0) -> tuple[bool, float]:
        """통과 여부와, 막혔다면 몇 초 뒤에 오면 되는지를 돌려준다."""
        with self._lock:
            if key not in self._buckets:
                cfg = PLANS.get(plan, PLANS["free"])
                self._buckets[key] = Bucket(float(cfg["burst"]),
                                            cfg["rpm"] / 60.0)
            b, now = self._buckets[key], time.monotonic()
            # 1) 지난 시간만큼 채운다 (넘치면 용량까지만)
            b.tokens = min(b.capacity,
                           b.tokens + (now - b.updated) * b.refill_per_sec)
            b.updated = now
            # 2) 표가 충분하면 내고 통과, 모자라면 기다릴 시간을 알려 준다
            if b.tokens >= cost:
                b.tokens -= cost
                return True, 0.0
            return False, round((cost - b.tokens) / b.refill_per_sec, 2)

    def remaining(self, key: str) -> float:
        """남은 표 개수 (응답 헤더에 넣어 주면 친절하다)."""
        b = self._buckets.get(key)
        return round(b.tokens, 2) if b else 0.0


if __name__ == "__main__":
    rl = RateLimiter()
    print("[free 등급 사용자가 8번 연속 호출]")
    for i in range(1, 9):
        ok, wait = rl.allow("u-free", "free")
        state = "통과" if ok else f"차단 ({wait}초 뒤 재시도)"
        print(f"  {i}번째: {state}  남은 표 {rl.remaining('u-free')}")
