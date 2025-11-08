# 15분 틱 추론 서비스를 위한 Dockerfile
FROM python:3.9-slim

# 작업 디렉토리 설정
WORKDIR /app

# 시스템 패키지 업데이트 및 필요한 패키지 설치
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    git \
    curl \
    wget \
    libhdf5-dev \
    libhdf5-serial-dev \
    python3-dev \
    python3-pip \
    python3-setuptools \
    python3-wheel \
    && rm -rf /var/lib/apt/lists/*

# Python 의존성 설치 (15분 틱 최적화)
COPY requirements.txt .
RUN pip install --upgrade pip setuptools wheel
RUN pip install --no-cache-dir -r requirements.txt

# 애플리케이션 코드 복사
COPY . .

# 모델 및 데이터 디렉토리 생성
RUN mkdir -p /app/results /app/data /app/models /app/logs

# 환경 변수 설정 (15분 틱 최적화)
ENV PYTHONPATH=/app
ENV ENVIRONMENT=production
ENV DEBUG=false
ENV TICK_INTERVAL=15
ENV MAX_CONCURRENT_REQUESTS=20
ENV BATCH_SIZE=32

# 포트 노출
EXPOSE 8000

# 헬스 체크 (15분 틱 최적화)
HEALTHCHECK --interval=15s --timeout=10s --start-period=30s --retries=5 \
    CMD curl -f http://localhost:8000/health || exit 1

# 서버 실행 (15분 틱 최적화)
CMD ["python", "-u", "run_server.py"] 