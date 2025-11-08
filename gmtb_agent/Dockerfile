FROM python:3.11-slim

WORKDIR /app

# 시스템 의존성 설치 (캐시 최적화를 위해 먼저)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# 의존성 파일 복사 및 설치 (레이어 분리로 캐시 최적화)
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 프로젝트 파일 복사
COPY . .

# 포트 노출
EXPOSE 8080

# 기본 명령어
CMD ["python", "main.py"]

