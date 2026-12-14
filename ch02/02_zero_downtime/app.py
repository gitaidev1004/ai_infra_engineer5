# -*- coding: utf-8 -*-
"""무중단 배포 실습용 AI 추론 API 서버.

실제 AI 서버의 특징을 흉내 낸다: 느린 시작, 느린 추론, 안전한 종료.
"""
import json, os, signal, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8000"))
APP_VERSION = os.environ.get("APP_VERSION", "1.0")
MODEL_VERSION = os.environ.get("MODEL_VERSION", "v1")
LOAD_SEC = float(os.environ.get("MODEL_LOAD_SEC", "20"))
INFER_SEC = float(os.environ.get("INFER_SEC", "0.3"))

# 서버의 상태를 나타내는 세 개의 깃발
STATE = {"ready": False, "alive": True, "closing": False}
INFLIGHT = {"count": 0}            # 처리 중인 요청 수
LOCK = threading.Lock()

def load_model():
    """모델 적재 흉내. 다 올라가면 ready를 켠다."""
    print("[model] 적재 시작 version=%s" % MODEL_VERSION, flush=True)
    time.sleep(LOAD_SEC)
    STATE["ready"] = True
    print("[model] 적재 완료 — 요청 받기 시작", flush=True)

def on_sigterm(signum, frame):
    """종료 신호를 받으면 새 요청만 막고 바로 죽지는 않는다."""
    print("[signal] SIGTERM 수신 — 새 요청을 거절한다", flush=True)
    STATE["closing"] = True
    STATE["ready"] = False

class Handler(BaseHTTPRequestHandler):

    def _send(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass                       # 접속 로그는 끈다

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/healthz":                 # Liveness용
            self._send(200 if STATE["alive"] else 500, {"alive": True})
        elif path == "/readyz":                # Readiness용
            why = "closing" if STATE["closing"] else "loading"
            if STATE["ready"]:
                self._send(200, {"status": "ready"})
            else:
                self._send(503, {"status": why})
        elif path == "/version":
            self._send(200, {"app": APP_VERSION, "model": MODEL_VERSION})
        elif path == "/predict":
            self.predict()
        else:
            self._send(404, {"error": "not found"})

    def predict(self):
        """추론 요청. 처리 중 개수를 세어야 안전하게 종료할 수 있다."""
        if not STATE["ready"]:
            self._send(503, {"error": "not ready"})
            return
        with LOCK:
            INFLIGHT["count"] += 1
        try:
            time.sleep(INFER_SEC)              # 추론에 걸리는 시간
            self._send(200, {"label": "cat", "score": 0.97,
                             "app": APP_VERSION, "model": MODEL_VERSION})
        finally:
            with LOCK:
                INFLIGHT["count"] -= 1

signal.signal(signal.SIGTERM, on_sigterm)
signal.signal(signal.SIGINT, on_sigterm)
threading.Thread(target=load_model, daemon=True).start()

server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
server.timeout = 0.5
print("[server] 포트 %d 에서 대기 중" % PORT, flush=True)
while not STATE["closing"]:
    server.handle_request()

# 종료 절차: 처리 중인 요청이 끝날 때까지 최대 20초 기다린다
waited = 0.0
while INFLIGHT["count"] > 0 and waited < 20.0:
    print("[shutdown] 남은 요청 %d건" % INFLIGHT["count"], flush=True)
    time.sleep(0.5)
    waited += 0.5
server.server_close()
print("[shutdown] 정상 종료", flush=True)
