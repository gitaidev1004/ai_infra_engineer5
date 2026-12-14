# ── 1단계: 빌드 전용 (의존성 설치) ─────────────────
FROM python:3.13-slim AS builder
WORKDIR /build
# 의존성 목록만 먼저 복사 → 코드가 바뀌어도 캐시가 유지된다
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# ── 2단계: 실행 전용 (최종 이미지) ─────────────────
FROM python:3.13-slim

# 1) 전용 계정 (-r 시스템 계정, -u 번호 고정, 로그인 금지)
RUN groupadd -r -g 10001 aiapp \
 && useradd -r -u 10001 -g aiapp -s /sbin/nologin -d /app aiapp

# 2) 코드 폴더를 만들고 소유자를 그 계정으로 바꾼다
WORKDIR /app
RUN mkdir -p /app/tmp && chown -R aiapp:aiapp /app

# 3) 빌드 단계의 라이브러리만 가져온다 (컴파일러는 빼고)
COPY --from=builder --chown=aiapp:aiapp /root/.local /home/aiapp/.local
COPY --chown=aiapp:aiapp app/ /app/

# 4) 라이브러리 경로와 파이썬 동작
ENV PATH=/home/aiapp/.local/bin:$PATH \
    PYTHONPATH=/home/aiapp/.local/lib/python3.13/site-packages \
    PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

# 5) 여기서부터 모든 명령이 aiapp 계정으로 실행된다
USER 10001:10001
# 6) 1024 미만 포트는 비루트가 열 수 없으므로 8000 을 쓴다
EXPOSE 8000
CMD ["python", "main.py"]
