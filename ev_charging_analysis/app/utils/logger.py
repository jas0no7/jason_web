"""日志工具模块"""
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

from .helpers import ensure_directory


def get_logger(name: str, log_file: Optional[Path] = None) -> logging.Logger:
    """获取带轮转功能的日志记录器"""

    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    if log_file:
        ensure_directory(log_file.parent)
        file_handler = RotatingFileHandler(log_file, maxBytes=2 * 1024 * 1024, backupCount=5, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger
