"""爬虫接口路由"""
from fastapi import APIRouter, BackgroundTasks

from ..services.spider_service import run_spider

router = APIRouter(prefix="/crawl", tags=["爬虫"])


@router.post("")
async def trigger_crawl(background_tasks: BackgroundTasks) -> dict:
    """触发异步爬虫任务"""

    def task_wrapper() -> None:
        """后台执行爬虫"""

        run_spider()

    background_tasks.add_task(task_wrapper)
    return {"message": "爬虫任务已提交"}
