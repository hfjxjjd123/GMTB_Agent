"""
API 엔드포인트 패키지
각 엔드포인트별로 분리된 모듈들을 포함합니다.
"""

from .health import router as health_router
from .predict import router as predict_router
from .docs import router as docs_router

__all__ = [
    'health_router',
    'predict_router',
    'docs_router'
] 