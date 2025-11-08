"""
API 엔드포인트 정의
15분 틱 BTCUSDT 추론 API의 모든 엔드포인트를 포함합니다.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from config.config import DEBUG
from api.endpoints import health_router, predict_router, docs_router

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """FastAPI 애플리케이션 생성"""
    app = FastAPI(
        title="15분 틱 BTCUSDT 추론 API",
        description="15분 틱 단위 BTCUSDT 포지션 예측을 위한 REST API 서버",
        version="1.0.0",
        debug=DEBUG
    )

    # CORS 설정
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 라우터 등록
    app.include_router(health_router)
    app.include_router(predict_router)
    app.include_router(docs_router)

    return app 