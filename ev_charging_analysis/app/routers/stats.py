"""统计接口路由"""
from collections import Counter
from typing import Dict

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..models.station_model import Station
from ..services.db_service import get_session

router = APIRouter(prefix="/stats", tags=["统计"])


def get_db():
    """依赖注入数据库会话"""

    with get_session() as session:
        yield session


@router.get("")
async def get_stats(db: Session = Depends(get_db)) -> Dict:
    """汇总统计信息"""

    total_count = db.query(func.count(Station.id)).scalar() or 0
    city_counts = db.query(Station.city, func.count(Station.id)).group_by(Station.city).all()
    top_cities = sorted(city_counts, key=lambda x: x[1], reverse=True)[:5]

    idle_ratios = []
    for station in db.query(Station.idle_dc, Station.idle_ac, Station.total_dc, Station.total_ac):
        total = (station.total_dc or 0) + (station.total_ac or 0)
        idle = (station.idle_dc or 0) + (station.idle_ac or 0)
        if total:
            idle_ratios.append(idle / total)
    avg_idle = sum(idle_ratios) / len(idle_ratios) if idle_ratios else None

    operator_counts = db.query(Station.operator_name, func.count(Station.id)).group_by(Station.operator_name).all()

    return {
        "total": total_count,
        "top_cities": [{"city": city, "count": count} for city, count in top_cities],
        "avg_idle_ratio": avg_idle,
        "operators": [{"operator": op or "未知", "count": cnt} for op, cnt in operator_counts],
    }
