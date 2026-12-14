# 파이썬 3.13 기반 — 추가 패키지가 필요 없는 가벼운 이미지
FROM python:3.13-slim

WORKDIR /app
COPY app.py /app/app.py

# 로그가 버퍼에 쌓이지 않고 바로 나오게 한다
ENV PYTHONUNBUFFERED=1
ENV PORT=8000
EXPOSE 8000

# exec 형식으로 적어야 SIGTERM이 파이썬에 직접 전달된다
CMD ["python", "/app/app.py"]
