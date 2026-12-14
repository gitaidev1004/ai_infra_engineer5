"""세 가지 방법으로 이상을 탐지하고 둘 이상이 동의할 때 확정한다."""
import statistics
MIN_SAMPLES, Z_LIMIT, MA_RATIO = 10, 3.0, 1.8
def by_threshold(value, compare, threshold):
    """① 임계치 — 기준보다 크거나 작으면 이상."""
    if value is None:
        return False, "값 없음"
    if compare == "gt":
        return value > threshold, f"{value:.3f} > {threshold}"
    return value < threshold, f"{value:.3f} < {threshold}"
def by_moving_average(value, history, compare, ratio=MA_RATIO):
    """② 이동 평균 — 최근 평균 대비 몇 배인지 본다."""
    if value is None or len(history) < MIN_SAMPLES:
        return False, "표본 부족"
    avg = statistics.fmean(history)
    if avg == 0:
        return False, "평균 0"
    rate = value / avg
    hit = rate > ratio if compare == "gt" else rate < (1 / ratio)
    return hit, f"평균 {avg:.3f} 대비 {rate:.2f}배"
def by_zscore(value, history, limit=Z_LIMIT):
    """③ Z 점수 — 평소 분포에서 몇 표준편차 떨어졌는가."""
    if value is None or len(history) < MIN_SAMPLES:
        return False, "표본 부족"
    avg, sd = statistics.fmean(history), statistics.stdev(history)
    if sd < 1e-9:
        # 전혀 흔들리지 않던 값이 바뀌면 그 자체가 이상이다
        return value != avg, "편차 0"
    z = (value - avg) / sd
    return abs(z) > limit, f"Z={z:+.2f}"
def detect(value, history, compare, threshold):
    """세 판정을 모아 둘 이상이 동의하면 이상으로 확정한다."""
    votes = {"임계치": by_threshold(value, compare, threshold),
             "이동평균": by_moving_average(value, history, compare),
             "Z점수": by_zscore(value, history)}
    agree = [name for name, (hit, _) in votes.items() if hit]
    return {"anomaly": len(agree) >= 2, "agree": agree, "value": value,
            "detail": {n: t for n, (_, t) in votes.items()}}
if __name__ == "__main__":
    past = [0.61, 0.59, 0.63, 0.60, 0.62, 0.58, 0.61, 0.64, 0.60, 0.59,
            0.62, 0.61]        # 평소 600ms 근처였던 응답시간
    for now in (0.63, 1.10, 2.40):
        out = detect(now, past, "gt", 1.2)
        mark = "이상" if out["anomaly"] else "정상"
        print(f"현재 {now:.2f}초 -> {mark}  동의 {out['agree']}")
