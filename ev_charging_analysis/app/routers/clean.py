"""清洗接口路由"""
from fastapi import APIRouter

from ..services.etl_service import run_clean_pipeline

router = APIRouter(prefix="/clean", tags=["清洗"])


@router.post("")
async def trigger_clean() -> dict:
    """触发清洗任务"""

    clean_data = run_clean_pipeline()
    return {"message": "清洗完成", "count": len(clean_data)}
