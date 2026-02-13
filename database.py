import aiosqlite
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.future import select
from sqlalchemy import event
from models import Base, User, Monitor, MonitorResult, Incident, Heartbeat
import bcrypt
from datetime import datetime, timedelta
import json

DATABASE_URL = "sqlite+aiosqlite:///./uptime.db"

engine = create_async_engine(DATABASE_URL, echo=False, connect_args={"check_same_thread": False})
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def init_db():
    """Initialize database and create default user"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create default admin user
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.username == "admin"))
        user = result.scalar_one_or_none()
        
        if not user:
            password_hash = bcrypt.hashpw("admin123".encode(), bcrypt.gensalt()).decode()
            admin = User(username="admin", password_hash=password_hash)
            session.add(admin)
            await session.commit()

async def get_session():
    """Dependency for FastAPI routes"""
    async with AsyncSessionLocal() as session:
        yield session

async def verify_user(username: str, password: str) -> bool:
    """Verify user credentials"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.username == username))
        user = result.scalar_one_or_none()
        
        if user and bcrypt.checkpw(password.encode(), user.password_hash.encode()):
            return True
        return False

async def create_monitor(name: str, monitor_type: str, target: str, **kwargs):
    """Create a new monitor"""
    async with AsyncSessionLocal() as session:
        monitor = Monitor(
            name=name,
            type=monitor_type,
            target=target,
            interval=kwargs.get('interval', 60),
            timeout=kwargs.get('timeout', 10),
            retries=kwargs.get('retries', 3),
            failure_threshold=kwargs.get('failure_threshold', 3),
            config=json.dumps(kwargs.get('config', {}))
        )
        session.add(monitor)
        await session.commit()
        await session.refresh(monitor)
        return monitor

async def get_all_monitors():
    """Get all monitors"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Monitor))
        return result.scalars().all()

async def get_monitor(monitor_id: int):
    """Get single monitor"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Monitor).where(Monitor.id == monitor_id))
        return result.scalar_one_or_none()

async def update_monitor(monitor_id: int, **kwargs):
    """Update monitor fields"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Monitor).where(Monitor.id == monitor_id))
        monitor = result.scalar_one_or_none()
        
        if monitor:
            for key, value in kwargs.items():
                if key == 'config' and isinstance(value, dict):
                    value = json.dumps(value)
                if hasattr(monitor, key):
                    setattr(monitor, key, value)
            await session.commit()
            await session.refresh(monitor)
        return monitor

async def delete_monitor(monitor_id: int):
    """Delete a monitor"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Monitor).where(Monitor.id == monitor_id))
        monitor = result.scalar_one_or_none()
        
        if monitor:
            await session.delete(monitor)
            await session.commit()
            return True
        return False

async def save_result(monitor_id: int, status: str, response_time: float = None, message: str = None):
    """Save monitor check result"""
    async with AsyncSessionLocal() as session:
        result = MonitorResult(
            monitor_id=monitor_id,
            status=status,
            response_time=response_time,
            message=message
        )
        session.add(result)
        await session.commit()
        return result

async def get_monitor_results(monitor_id: int, limit: int = 50):
    """Get recent results for a monitor"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(MonitorResult)
            .where(MonitorResult.monitor_id == monitor_id)
            .order_by(MonitorResult.checked_at.desc())
            .limit(limit)
        )
        return result.scalars().all()

async def get_uptime_percentage(monitor_id: int, hours: int = 24):
    """Calculate uptime percentage"""
    async with AsyncSessionLocal() as session:
        since = datetime.utcnow() - timedelta(hours=hours)
        result = await session.execute(
            select(MonitorResult)
            .where(MonitorResult.monitor_id == monitor_id)
            .where(MonitorResult.checked_at >= since)
        )
        results = result.scalars().all()
        
        if not results:
            return 100.0
        
        up_count = sum(1 for r in results if r.status == "UP")
        return (up_count / len(results)) * 100

async def create_incident(monitor_id: int):
    """Create a new incident"""
    async with AsyncSessionLocal() as session:
        incident = Incident(monitor_id=monitor_id)
        session.add(incident)
        await session.commit()
        await session.refresh(incident)
        return incident

async def resolve_incident(monitor_id: int):
    """Resolve active incident"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Incident)
            .where(Incident.monitor_id == monitor_id)
            .where(Incident.resolved_at == None)
            .order_by(Incident.started_at.desc())
        )
        incident = result.scalar_one_or_none()
        
        if incident:
            incident.resolved_at = datetime.utcnow()
            incident.duration_seconds = int((incident.resolved_at - incident.started_at).total_seconds())
            await session.commit()

async def get_monitor_incidents(monitor_id: int, limit: int = 10):
    """Get recent incidents"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Incident)
            .where(Incident.monitor_id == monitor_id)
            .order_by(Incident.started_at.desc())
            .limit(limit)
        )
        return result.scalars().all()

async def update_heartbeat(monitor_id: int):
    """Update heartbeat timestamp"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Heartbeat).where(Heartbeat.monitor_id == monitor_id)
        )
        heartbeat = result.scalar_one_or_none()
        
        if heartbeat:
            heartbeat.last_ping_at = datetime.utcnow()
        else:
            heartbeat = Heartbeat(monitor_id=monitor_id, last_ping_at=datetime.utcnow())
            session.add(heartbeat)
        
        await session.commit()

async def get_heartbeat(monitor_id: int):
    """Get heartbeat status"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Heartbeat).where(Heartbeat.monitor_id == monitor_id)
        )
        return result.scalar_one_or_none()

async def get_monitor_status():
    """Get status summary for all monitors"""
    async with AsyncSessionLocal() as session:
        monitors = await get_all_monitors()
        status_data = []
        
        for monitor in monitors:
            # Get latest result
            result = await session.execute(
                select(MonitorResult)
                .where(MonitorResult.monitor_id == monitor.id)
                .order_by(MonitorResult.checked_at.desc())
                .limit(1)
            )
            latest = result.scalar_one_or_none()
            
            # Get uptime
            uptime = await get_uptime_percentage(monitor.id, 24)
            
            # Check for active incident
            incident_result = await session.execute(
                select(Incident)
                .where(Incident.monitor_id == monitor.id)
                .where(Incident.resolved_at == None)
            )
            has_incident = incident_result.scalar_one_or_none() is not None
            
            status_data.append({
                'monitor': monitor,
                'latest': latest,
                'uptime': uptime,
                'has_incident': has_incident
            })
        
        return status_data
