"""FastAPI应用入口"""
from fastapi import FastAPI

from .core.config import get_settings
from .core.scheduler import create_scheduler
from .routers import clean, crawl, stations, stats
from .services.db_service import init_db
from .services.etl_service import run_clean_pipeline
from .services.spider_service import run_spider

settings = get_settings()
app = FastAPI(title=settings.app_name, version=settings.app_version)


@app.on_event("startup")
def on_startup() -> None:
    """应用启动时初始化"""

    init_db()
    create_scheduler(run_spider, run_clean_pipeline)


app.include_router(crawl.router)
app.include_router(clean.router)
app.include_router(stations.router)
app.include_router(stats.router)


@app.get("/")
def index() -> dict:
    """根路径提示"""

    return {"message": "欢迎使用新能源充电桩分析系统 API"}
