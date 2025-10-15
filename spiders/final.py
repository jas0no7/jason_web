"""异步星星充电爬虫脚本"""
import asyncio
from pathlib import Path

from ev_charging_analysis.app.services.spider_service import run_spider


async def main() -> None:
    """脚本异步入口"""

    await asyncio.to_thread(run_spider)


if __name__ == "__main__":
    asyncio.run(main())
