from typing import Dict
from fastapi import APIRouter

router = APIRouter()

@router.get("/docs")
async def get_docs():
    """API 문서"""
    return {
        "message": "API 문서는 /docs 엔드포인트에서 확인할 수 있습니다",
        "endpoints": {
            "GET /": "서비스 정보",
            "GET /health": "헬스 체크",
            "GET /model/info": "모델 정보",
            "POST /predict/tick": "15분 틱 예측",
            "GET /requirements": "데이터 요구사항"
        }
    } 