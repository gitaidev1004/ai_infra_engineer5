# ── 1단계 : builder — 패키지를 미리 만들어 둔다 ──
FROM python:3.13-slim AS builder
WORKDIR /build
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt

# ── 2단계 : runtime — 만들어진 것만 옮겨 담는다 ──
FROM python:3.13-slim AS runtime
RUN useradd --create-home --uid 10001 appuser   # root 로 안 돌린다
WORKDIR /app
COPY --from=builder /wheels /wheels
COPY requirements.txt .
RUN pip install --no-cache-dir --no-index --find-links=/wheels \
        -r requirements.txt && rm -rf /wheels
COPY app.py .
# 로그가 버퍼에 갇히지 않게 한다 — kubectl logs 로 바로 보여야 한다
ENV PYTHONUNBUFFERED=1 MODEL_PATH=/app/model.joblib LOG_LEVEL=INFO
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
    CMD python -c "import urllib.request;\
urllib.request.urlopen('http://127.0.0.1:8000/health')" || exit 1
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
