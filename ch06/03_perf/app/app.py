"""이미지 분류 API — 단계별 처리 시간을 히스토그램으로 내보낸다."""
import os, random, time
from fastapi import FastAPI, Response
from prometheus_client import (CONTENT_TYPE_LATEST, Counter, Gauge,
                               Histogram, generate_latest)
from pydantic import BaseModel
WARMUP_SEC = float(os.getenv("WARMUP_SEC", "25"))
INFER_MS = float(os.getenv("INFER_MS", "420"))
EXTRA_DELAY_MS = float(os.getenv("EXTRA_DELAY_MS", "0"))  # 시나리오 주입용
app, BOOTED_AT = FastAPI(title="vision-api"), time.time()
REQS = Counter("vision_requests_total", "처리한 요청 수", ["status"])
# 백분위수를 제대로 구하려면 구간을 서비스에 맞춰 잡아야 한다
LAT = Histogram("vision_latency_seconds", "단계별 처리 시간(초)", ["stage"],
                buckets=(0.05, 0.1, 0.2, 0.4, 0.8, 1.6, 3.2, 6.4))
QUEUE = Gauge("vision_inflight_requests", "처리 중인 요청 수")
class Req(BaseModel):
    image_id: str
@app.get("/health")
def health():
    """기동 중에는 503 을 돌려 Probe 가 기다리게 한다."""
    up = time.time() - BOOTED_AT
    if up < WARMUP_SEC:
        return Response('{"status":"warming"}', status_code=503,
                        media_type="application/json")
    return {"status": "ok", "uptime_sec": round(up, 1)}
@app.post("/classify")
def classify(req: Req):
    """이미지 한 장을 분류한다. 단계마다 시간을 따로 잰다."""
    QUEUE.inc()
    t0 = time.perf_counter()
    try:
        with LAT.labels(stage="inference").time():
            base = INFER_MS + EXTRA_DELAY_MS    # 추론을 흉내 낸다
            time.sleep(base * random.uniform(0.85, 1.35) / 1000)
        return {"image_id": req.image_id, "label": "cat"}
    finally:
        LAT.labels(stage="total").observe(time.perf_counter() - t0)
        REQS.labels(status="200").inc()
        QUEUE.dec()
@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
