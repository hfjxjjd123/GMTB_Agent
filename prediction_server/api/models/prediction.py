"""
예측 관련 API 모델
15분 틱 BTCUSDT 추론 API의 예측 요청/응답 모델을 포함합니다.
"""

from typing import Dict, Any
from pydantic import BaseModel, Field


class TickPredictionRequest(BaseModel):
    tick_current_time: str = Field(..., description="현재 틱의 open time (ISO format: unixtimestamp second")
    tick_data: Dict[str, Any] = Field(..., description="15분 전체 틱에 대해 보간된 1행 데이터")


class TickPredictionResponse(BaseModel):
    success: bool = Field(..., description="성공 여부")
    tick_req_time: str = Field(..., description="예측한 틱의 open time")
    position: float = Field(..., description="예측된 포지션 (-1.0 ~ 1.0)")

