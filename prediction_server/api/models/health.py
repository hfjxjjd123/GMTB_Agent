"""
헬스 체크 관련 API 모델
15분 틱 BTCUSDT 추론 API의 헬스 체크 응답 모델을 포함합니다.
"""

from typing import Dict, Any
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """헬스 체크 응답 모델"""
    status: str = Field(..., description="서비스 상태")
    timestamp: str = Field(..., description="체크 시간")
    model_info: Dict[str, Any] = Field(..., description="모델 정보") 