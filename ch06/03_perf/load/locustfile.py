"""이미지 분류 API 부하 테스트 — 단계별로 동시 사용자를 올린다."""
import random
from locust import HttpUser, LoadTestShape, between, events, task
# 단계: (시작 후 경과 초, 동시 사용자 수, 초당 투입 수)
STAGES = [(120, 5, 1), (300, 25, 5), (480, 50, 10),
          (660, 100, 20), (840, 150, 25), (1020, 5, 50)]
class StepLoad(LoadTestShape):
    """시간이 지남에 따라 동시 사용자 수를 바꾼다."""
    def tick(self):
        t = self.get_run_time()
        for end_sec, users, rate in STAGES:
            if t < end_sec:
                return (users, rate)
        return None     # None 을 돌려주면 시험이 끝난다
class VisionUser(HttpUser):
    wait_time = between(0.5, 1.5)
    @task(9)            # 열 번 중 아홉 번은 분류 요청
    def classify(self):
        body = {"image_id": f"img-{random.randint(1, 9999):04d}"}
        with self.client.post("/classify", json=body, timeout=10,
                              name="POST /classify",
                              catch_response=True) as res:
            if res.status_code != 200:
                res.failure(f"상태 코드 {res.status_code}")
            elif res.elapsed.total_seconds() > 3.0:
                res.failure("3초 초과")   # 느린 것도 실패로 센다
            else:
                res.success()
    @task(1)
    def health(self):
        self.client.get("/health", name="GET /health", timeout=5)
@events.test_stop.add_listener
def on_stop(environment, **kwargs):
    s = environment.stats.total
    print(f"총 요청 {s.num_requests:,}건 / 실패 {s.num_failures:,}건  "
          f"p95 {s.get_response_time_percentile(0.95):.0f}ms")
