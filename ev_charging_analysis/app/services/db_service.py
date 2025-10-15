"""数据库服务模块"""
from contextlib import contextmanager
from typing import Iterable, List, Optional

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from ..core.config import get_settings
from ..models.station_model import Base, Station
from ..utils.logger import get_logger

settings = get_settings()
logger = get_logger(__name__)

def _create_engine() -> Engine:
    """创建SQLAlchemy引擎"""

    url = (
        f"mysql+pymysql://{settings.mysql_user}:{settings.mysql_password}"  # noqa: S608
        f"@{settings.mysql_host}:{settings.mysql_port}/{settings.mysql_db}?charset={settings.mysql_charset}"
    )
    return create_engine(url, pool_pre_ping=True, pool_recycle=3600)


engine = _create_engine()
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def init_db() -> None:
    """初始化数据库"""

    Base.metadata.create_all(bind=engine)


@contextmanager
def get_session() -> Iterable[Session]:
    """获取数据库会话"""

    session = SessionLocal()
    try:
        yield session
        session.commit()
    except SQLAlchemyError as exc:  # noqa: BLE001
        session.rollback()
        logger.exception("数据库操作失败: %s", exc)
        raise
    finally:
        session.close()


def upsert_station(clean_data: dict) -> None:
    """插入或更新充电站数据"""

    with get_session() as session:
        existing: Optional[Station] = session.query(Station).filter(Station.station_id == clean_data["station_id"]).one_or_none()
        if existing:
            for field, value in clean_data.items():
                if field == "station_id":
                    continue
                setattr(existing, field, value)
        else:
            session.add(Station(**clean_data))


def bulk_upsert(stations: List[dict]) -> None:
    """批量写入数据"""

    for station in stations:
        upsert_station(station)
