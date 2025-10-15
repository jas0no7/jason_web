"""充电站查询路由"""
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..models.station_model import Station
from ..services.db_service import get_session

router = APIRouter(prefix="/stations", tags=["充电站"])


def get_db():
    """FastAPI依赖注入数据库会话"""

    with get_session() as session:
        yield session


@router.get("")
async def list_stations(
    city: Optional[str] = Query(default=None, description="城市过滤"),
    operator: Optional[str] = Query(default=None, description="运营商过滤"),
    min_idle_ratio: Optional[float] = Query(default=None, ge=0, le=1, description="空闲桩比例下限"),
    min_rating: Optional[float] = Query(default=None, ge=0, le=5, description="最低评分"),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> List[dict]:
    """查询充电站列表"""

    query = db.query(Station)
    if city:
        query = query.filter(Station.city == city)
    if operator:
        query = query.filter(Station.operator_name == operator)
    if min_rating is not None:
        query = query.filter(Station.rating >= min_rating)

    stations = query.limit(limit).all()
    results = []
    for station in stations:
        idle_dc = station.idle_dc or 0
        idle_ac = station.idle_ac or 0
        total = (station.total_dc or 0) + (station.total_ac or 0)
        idle_ratio = (idle_dc + idle_ac) / total if total else None
        if min_idle_ratio is not None and (idle_ratio or 0) < min_idle_ratio:
            continue
        results.append({
            "station_id": station.station_id,
            "station_name": station.station_name,
            "city": station.city,
            "operator_name": station.operator_name,
            "idle_ratio": idle_ratio,
            "rating": station.rating,
            "address": station.address,
            "price": {
                "elec": station.price_elec,
                "service": station.price_service,
                "total": station.total_price,
            },
        })
    return results
