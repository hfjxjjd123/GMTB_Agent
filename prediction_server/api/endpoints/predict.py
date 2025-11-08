from fastapi import APIRouter, HTTPException
import logging

from api.models.prediction import (
    TickPredictionRequest,
    TickPredictionResponse
)

logger = logging.getLogger(__name__)
router = APIRouter()

inference_service = None

def get_service():
    global inference_service
    if inference_service is None:
        # 기본적으로 Binance 초기화 사용
        from ai_engine.server import get_inference_service
        inference_service = get_inference_service()
    return inference_service

@router.get("/predict")
async def get_prediction():
    """현재 데이터로 예측만 수행 (데이터 업데이트 없음)"""
    service = get_service()
    
    try:
        # 다음 틱의 position 예측 (데이터 추가 없이)
        prediction_result = service.predict_15m_tick()
        
        # position 값만 추출하여 반환
        position = prediction_result["position"]
        
        logging.info(f"예측된 position: {position}")
        
        return {
            "success": True,
            "position": float(position),
            "timestamp": prediction_result.get("timestamp", ""),
            "symbol": service.symbol
        }
        
    except Exception as e:
        logging.error(f"예측 실패: {e}")
        raise HTTPException(status_code=500, detail=f"예측 실패: {str(e)}")


@router.post("/update/next_tick", response_model=TickPredictionResponse)
async def update_next_tick(request: TickPredictionRequest):
    service = get_service()
    
    try:
        # 새로운 데이터 포인트 추가
        service.add_data_point(request.tick_data)
        
        # 다음 틱의 position 예측
        prediction_result = service.predict_15m_tick()
        
        # position 값만 추출하여 반환
        position = prediction_result["position"]
        
        logging.info(f"예측된 position: {position}")
        
        return TickPredictionResponse(
            success=True,
            position=float(position),
            tick_req_time=request.tick_current_time
        )
        
    except Exception as e:
        logging.error(f"15분 틱 예측 실패: {e}")
        raise HTTPException(status_code=500, detail=f"15분 틱 예측 실패: {str(e)}")
