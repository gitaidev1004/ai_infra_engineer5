# 1) 바탕이 되는 이미지를 고른다
#    slim 계열은 용량이 작아 배포가 빠르다
FROM python:3.13-slim

# 2) 컨테이너 안에서 작업할 폴더를 정한다
WORKDIR /app

# 3) 파이썬이 찌꺼기 파일을 만들지 않게 하고
#    출력이 바로 로그에 찍히게 한다
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 4) 패키지 목록만 먼저 복사한다 (층 재사용을 위해)
COPY requirements.txt .

# 5) 패키지를 설치한다. 캐시를 남기지 않아 용량을 줄인다
RUN pip install --no-cache-dir -r requirements.txt

# 6) 소스코드를 복사한다 (자주 바뀌므로 뒤쪽에 둔다)
COPY app ./app

# 7) 관리자 계정이 아닌 일반 계정으로 실행한다
RUN useradd --create-home --shell /bin/bash appuser
USER appuser

# 8) 바깥에 열어 줄 포트를 알린다
EXPOSE 8000

# 9) 컨테이너가 시작될 때 실행할 명령
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
