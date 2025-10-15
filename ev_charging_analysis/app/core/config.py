"""配置模块"""
from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """应用配置"""

    app_name: str = Field("新能源充电桩分析系统", description="应用名称")
    app_version: str = Field("1.0.0", description="应用版本号")
    base_dir: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[2], description="项目根目录")
    city_file: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[2] / "spiders" / "sc_city.json", description="城市列表文件")
    raw_output: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[2] / "data" / "raw", description="原始数据输出目录")
    clean_output: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[2] / "data" / "clean", description="清洗数据输出目录")

    mysql_host: str = Field("120.26.146.244", description="数据库主机")
    mysql_port: int = Field(3306, description="数据库端口")
    mysql_user: str = Field("price_user", description="数据库用户名")
    mysql_password: str = Field("Edac2007!", description="数据库密码")
    mysql_db: str = Field("charging_data", description="数据库名称")
    mysql_charset: str = Field("utf8mb4", description="数据库字符集")

    http_timeout: float = Field(15.0, description="HTTP请求超时时间")
    http_retries: int = Field(3, description="HTTP请求重试次数")
    http_concurrency: int = Field(5, description="并发请求数量")

    scheduler_timezone: str = Field("Asia/Shanghai", description="调度器时区")
    scheduler_cron: str = Field("0 */6 * * *", description="定时任务Cron表达式")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """获取配置实例"""

    settings = Settings()
    settings.raw_output.mkdir(parents=True, exist_ok=True)
    settings.clean_output.mkdir(parents=True, exist_ok=True)
    return settings
