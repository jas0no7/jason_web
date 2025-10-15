"""调度器模块"""
from datetime import datetime
from typing import Callable

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from .config import get_settings
from ..utils.logger import get_logger

settings = get_settings()
logger = get_logger(__name__)


def create_scheduler(crawl_func: Callable[[], None], clean_func: Callable[[], None]) -> BackgroundScheduler:
    """创建后台调度器"""

    scheduler = BackgroundScheduler(timezone=settings.scheduler_timezone)

    def job_wrapper() -> None:
        """调度任务包装器"""

        logger.info("定时任务启动: %s", datetime.now())
        try:
            crawl_result = crawl_func()
            logger.info("定时爬虫执行结果: %s", crawl_result)
            clean_result = clean_func()
            logger.info("定时清洗执行结果: %s", clean_result)
        except Exception as exc:  # noqa: BLE001
            logger.exception("定时任务执行失败: %s", exc)

    trigger = CronTrigger.from_crontab(settings.scheduler_cron)
    scheduler.add_job(job_wrapper, trigger, name="crawl_clean_job", replace_existing=True)
    scheduler.start()
    return scheduler
