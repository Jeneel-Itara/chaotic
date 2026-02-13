from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Monitor(Base):
    __tablename__ = 'monitors'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    type = Column(String(50), nullable=False)  # http, keyword, json, ssl, tcp, heartbeat, domain, cron
    target = Column(String(500), nullable=False)
    interval = Column(Integer, default=60)  # seconds
    timeout = Column(Integer, default=10)  # seconds
    retries = Column(Integer, default=3)
    failure_threshold = Column(Integer, default=3)
    enabled = Column(Integer, default=1)  # 1 = enabled, 0 = paused
    config = Column(Text)  # JSON config for monitor-specific settings
    created_at = Column(DateTime, default=datetime.utcnow)
    
    results = relationship("MonitorResult", back_populates="monitor", cascade="all, delete-orphan")
    incidents = relationship("Incident", back_populates="monitor", cascade="all, delete-orphan")

class MonitorResult(Base):
    __tablename__ = 'monitor_results'
    
    id = Column(Integer, primary_key=True)
    monitor_id = Column(Integer, ForeignKey('monitors.id'), nullable=False)
    status = Column(String(20), nullable=False)  # UP, DOWN, WARNING
    response_time = Column(Float)  # milliseconds
    checked_at = Column(DateTime, default=datetime.utcnow)
    message = Column(Text)
    
    monitor = relationship("Monitor", back_populates="results")

class Incident(Base):
    __tablename__ = 'incidents'
    
    id = Column(Integer, primary_key=True)
    monitor_id = Column(Integer, ForeignKey('monitors.id'), nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    
    monitor = relationship("Monitor", back_populates="incidents")

class Heartbeat(Base):
    __tablename__ = 'heartbeats'
    
    id = Column(Integer, primary_key=True)
    monitor_id = Column(Integer, ForeignKey('monitors.id'), unique=True)
    last_ping_at = Column(DateTime, nullable=True)
