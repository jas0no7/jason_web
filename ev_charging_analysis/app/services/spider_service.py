"""异步爬虫服务"""
import asyncio
import hashlib
import json
from dataclasses import dataclass
from time import time
from typing import Any, Dict, List, Optional

import httpx

from ..core.config import get_settings
from ..utils.helpers import dump_json, load_json
from ..utils.logger import get_logger

settings = get_settings()
logger = get_logger(__name__)


@dataclass
class City:
    """城市配置数据类"""

    city: str
    lat: float
    lng: float
    positCity: str


class StarChargeSpider:
    """星星充电异步爬虫"""

    def __init__(self, client: Optional[httpx.AsyncClient] = None) -> None:
        self.client = client
        self._semaphore = asyncio.Semaphore(settings.http_concurrency)

    @staticmethod
    def _calc_signature(params: Dict[str, Any], timestamp: str) -> str:
        """计算接口签名"""

        param_str = "&".join(f"{k}={v}" for k, v in params.items())
        step1 = hashlib.md5(param_str.encode("utf-8")).hexdigest()
        step2 = hashlib.md5((step1 + str(timestamp)).encode("utf-8")).hexdigest()
        return step2.upper()

    async def _fetch_city(self, city: City) -> List[Dict[str, Any]]:
        """获取单个城市的数据"""

        timestamp = str(int(time() * 1000))
        params = {
            "allStation": "1",
            "equipmentType": "0",
            "lat": city.lat,
            "lng": city.lng,
            "nonce": "c6a476f1-a1d1-460a-aa2b-cc6e39f4a278",
            "orderType": "1",
            "page": "1",
            "pagecount": "10",
            "radius": "10000",
            "stubGroupTypes": "0,1",
            "timestamp": timestamp,
            "positCity": city.positCity,
        }
        headers = {
            "User-Agent": "Mozilla/5.0",
            "Content-Type": "application/x-www-form-urlencoded",
            "sid": "1760063732385",
            "X-Ca-Signature": self._calc_signature(params, timestamp),
            "X-Ca-Timestamp": timestamp,
            "x-uid": "ozGb50GA8a8SEq5jomuK8s3QNI0c",
            "channel-id": "100",
            "appVersion": "7.42.0.2",
            "Referer": "https://servicewechat.com/wxb8e2ba3a621b447d/289/page-frame.html",
        }

        data = "&".join(f"{k}={v}" for k, v in params.items())

        async with self._semaphore:
            retry = 0
            while retry <= settings.http_retries:
                try:
                    client = self.client or httpx.AsyncClient(timeout=settings.http_timeout)
                    response = await client.post(
                        "https://gateway.star-charge.com/apph5/xcxApiV2/wechat/stubGroup/list/query/noUser",
                        headers=headers,
                        content=data,
                    )
                    response.raise_for_status()
                    payload = response.json()
                    station_list = payload.get("data", {}).get("list", [])
                    logger.info("城市 %s 获取到 %s 条记录", city.city, len(station_list))
                    return station_list
                except (httpx.HTTPError, json.JSONDecodeError) as exc:  # noqa: PERF203
                    retry += 1
                    logger.warning("请求城市 %s 失败(%s/%s): %s", city.city, retry, settings.http_retries, exc)
                    await asyncio.sleep(2 * retry)
                finally:
                    if self.client is None:
                        await client.aclose()
            logger.error("城市 %s 请求多次失败", city.city)
            return []

    async def crawl(self) -> Dict[str, Any]:
        """执行爬虫任务"""

        city_data = load_json(settings.city_file)
        cities = [City(**item) for item in city_data]
        logger.info("准备爬取 %s 个城市", len(cities))

        tasks = [self._fetch_city(city) for city in cities]
        results = await asyncio.gather(*tasks)
        all_stations = [station for city_stations in results for station in city_stations]

        output = {
            "success": True,
            "total_count": len(all_stations),
            "timestamp": time(),
            "data": all_stations,
        }
        dump_json(settings.raw_output / "stations_raw.json", output)
        logger.info("爬虫完成，共采集 %s 条数据", len(all_stations))
        return output


def run_spider() -> Dict[str, Any]:
    """同步入口函数"""

    spider = StarChargeSpider()
    return asyncio.run(spider.crawl())
