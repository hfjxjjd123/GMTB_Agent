from datetime import datetime
from typing import Dict, Any
from fastapi import APIRouter
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health", response_model=Dict[str, Any])
async def health_check():
    """헬스 체크 엔드포인트"""
    try:
        from ai_engine.server import get_inference_service
        service = get_inference_service()
        
        is_healthy = (
            service.model is not None and 
            len(service.df) >= service.total_time_steps
        )
        
        return {
            "status": "healthy" if is_healthy else "unhealthy",
            "timestamp": datetime.now().isoformat(),
            "model_loaded": service.model is not None,
            "data_size": len(service.df),
            "min_required_data": service.total_time_steps,
            "symbol": service.symbol
        }
    except Exception as e:
        logger.error(f"헬스 체크 실패: {e}")
        return {
            "status": "unhealthy",
            "timestamp": datetime.now().isoformat(),
            "error": str(e)
        } 