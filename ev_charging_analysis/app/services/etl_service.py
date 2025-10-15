"""数据清洗服务"""
from datetime import datetime
from typing import Dict, List, Optional

from ..core.config import get_settings
from ..utils.helpers import dump_json
from ..utils.logger import get_logger
from .db_service import bulk_upsert

settings = get_settings()
logger = get_logger(__name__)


OPERATOR_KEYWORDS = {
    "星星充电": ["星星", "星星充电"],
    "开迈斯": ["开迈斯"],
    "蔚来": ["蔚来"],
    "特来电": ["特来电"],
    "国家电网": ["国网", "国家电网"],
}


def extract_operator_name(tags: List[dict]) -> Optional[str]:
    """根据标签识别运营商"""

    tag_names = [tag.get("name", "") for tag in tags or []]
    for operator, keywords in OPERATOR_KEYWORDS.items():
        for keyword in keywords:
            if any(keyword in tag for tag in tag_names):
                return operator
    return None


def map_station(raw: dict) -> Dict:
    """映射单条原始数据"""

    tags = raw.get("tags") or []
    extra_info = raw.get("extraInfo") or {}
    fee_info = (extra_info.get("stubGroupFeeInfo") or {}).get("actualFee") or {}
    ai_info = raw.get("aiAnalyzeResult") or {}

    mapped = {
        "station_id": str(raw.get("id")),
        "city": raw.get("city"),
        "station_name": raw.get("name"),
        "address": raw.get("address"),
        "latitude": raw.get("gisGcj02Lat"),
        "longitude": raw.get("gisGcj02Lng"),
        "operator_id": raw.get("equipmentOperatorId"),
        "operator_name": extract_operator_name(tags) or raw.get("equipmentOperatorName"),
        "total_dc": raw.get("dcCnt"),
        "total_ac": raw.get("acCnt"),
        "idle_dc": raw.get("dcIdleCnt"),
        "idle_ac": raw.get("acIdleCnt"),
        "fast_charge_kw": raw.get("equipmentUpKw"),
        "parking_policy": raw.get("parkingFeeInfo"),
        "notice": raw.get("noticeInfo"),
        "rating": (extra_info.get("stubGroupScore") or 0) or None,
        "ai_summary": ai_info.get("summary"),
        "satisfaction": ai_info.get("satisfactionRate"),
        "tags": ",".join(filter(None, [tag.get("name") for tag in tags])),
        "images": raw.get("imageUrls"),
        "start_time": raw.get("enableStartTime"),
        "end_time": raw.get("enableEndTime"),
        "price_elec": fee_info.get("eleAmount"),
        "price_service": fee_info.get("serviceAmount"),
        "total_price": fee_info.get("totalFee"),
        "raw_data": raw,
    }
    return mapped


def clean_raw_data(raw_payload: dict) -> List[Dict]:
    """对原始字典执行清洗"""

    data_list = raw_payload.get("data") or []
    clean_list = []
    for item in data_list:
        if not item.get("id"):
            continue
        mapped = map_station(item)
        clean_list.append(mapped)
    return clean_list


def clean_file(raw_path) -> List[Dict]:
    """清洗本地原始文件"""

    import json

    with open(raw_path, "r", encoding="utf-8") as f:
        raw_payload = json.load(f)
    return clean_raw_data(raw_payload)


def run_clean_pipeline(raw_file: Optional[str] = None) -> List[Dict]:
    """执行清洗管道"""

    raw_path = raw_file or settings.raw_output / "stations_raw.json"
    if isinstance(raw_path, str):
        raw_path = settings.base_dir / raw_path

    clean_data = clean_file(raw_path)
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    output_path = settings.clean_output / f"stations_clean_{timestamp}.json"
    dump_json(output_path, clean_data)
    bulk_upsert(clean_data)
    logger.info("清洗完成并写入数据库，共处理 %s 条", len(clean_data))
    return clean_data
