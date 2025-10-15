"""充电站ORM模型"""
from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, Float, Integer, JSON, String, Text
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Station(Base):
    """充电站表模型"""

    __tablename__ = "ev_charging_station"

    id = Column(Integer, primary_key=True, autoincrement=True)
    station_id = Column(String(64), index=True, unique=True, nullable=False)
    city = Column(String(128))
    station_name = Column(String(255))
    address = Column(String(512))
    latitude = Column(Float)
    longitude = Column(Float)
    operator_id = Column(String(64))
    operator_name = Column(String(128))
    total_dc = Column(Integer)
    total_ac = Column(Integer)
    idle_dc = Column(Integer)
    idle_ac = Column(Integer)
    fast_charge_kw = Column(Float)
    parking_policy = Column(Text)
    notice = Column(Text)
    rating = Column(Float)
    ai_summary = Column(Text)
    satisfaction = Column(Float)
    tags = Column(String(512))
    images = Column(JSON)
    start_time = Column(String(32))
    end_time = Column(String(32))
    price_elec = Column(Float)
    price_service = Column(Float)
    total_price = Column(Float)
    raw_data = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
