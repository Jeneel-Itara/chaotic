import asyncio
import httpx
import ssl
import socket
from datetime import datetime, timedelta
from abc import ABC, abstractmethod
import json
import dns.resolver

class BaseMonitor(ABC):
    def __init__(self, monitor, timeout=10, retries=3):
        self.monitor = monitor
        self.timeout = timeout
        self.retries = retries
        self.config = json.loads(monitor.config) if monitor.config else {}
    
    @abstractmethod
    async def check(self):
        """Perform the check and return (status, response_time, message)"""
        pass
    
    async def execute(self):
        """Execute check with retries"""
        for attempt in range(self.retries):
            try:
                return await self.check()
            except Exception as e:
                if attempt == self.retries - 1:
                    return "DOWN", None, f"Error: {str(e)}"
                await asyncio.sleep(1)

class HTTPMonitor(BaseMonitor):
    async def check(self):
        start = datetime.utcnow()
        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            response = await client.get(self.monitor.target)
            elapsed = (datetime.utcnow() - start).total_seconds() * 1000
            
            if 200 <= response.status_code < 400:
                return "UP", elapsed, f"HTTP {response.status_code}"
            else:
                return "DOWN", elapsed, f"HTTP {response.status_code}"

class KeywordMonitor(BaseMonitor):
    async def check(self):
        keyword = self.config.get('keyword', '')
        start = datetime.utcnow()
        
        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            response = await client.get(self.monitor.target)
            elapsed = (datetime.utcnow() - start).total_seconds() * 1000
            
            if response.status_code == 200:
                if keyword in response.text:
                    return "UP", elapsed, f"Keyword '{keyword}' found"
                else:
                    return "DOWN", elapsed, f"Keyword '{keyword}' not found"
            else:
                return "DOWN", elapsed, f"HTTP {response.status_code}"

class JSONValueMonitor(BaseMonitor):
    async def check(self):
        json_path = self.config.get('json_path', '')
        expected_value = self.config.get('expected_value', '')
        start = datetime.utcnow()
        
        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            response = await client.get(self.monitor.target)
            elapsed = (datetime.utcnow() - start).total_seconds() * 1000
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    # Simple path traversal (e.g., "data.status")
                    keys = json_path.split('.')
                    value = data
                    for key in keys:
                        value = value.get(key) if isinstance(value, dict) else None
                    
                    if str(value) == str(expected_value):
                        return "UP", elapsed, f"JSON value matches: {value}"
                    else:
                        return "DOWN", elapsed, f"Expected {expected_value}, got {value}"
                except Exception as e:
                    return "DOWN", elapsed, f"JSON parse error: {str(e)}"
            else:
                return "DOWN", elapsed, f"HTTP {response.status_code}"

class SSLMonitor(BaseMonitor):
    async def check(self):
        start = datetime.utcnow()
        
        # Parse hostname from target
        url = self.monitor.target.replace('https://', '').replace('http://', '')
        hostname = url.split('/')[0].split(':')[0]
        port = 443
        
        loop = asyncio.get_event_loop()
        
        def get_cert_info():
            context = ssl.create_default_context()
            with socket.create_connection((hostname, port), timeout=self.timeout) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()
                    return cert
        
        cert = await loop.run_in_executor(None, get_cert_info)
        elapsed = (datetime.utcnow() - start).total_seconds() * 1000
        
        # Parse expiry date
        expiry_date = datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y %Z')
        days_left = (expiry_date - datetime.utcnow()).days
        
        if days_left > 30:
            return "UP", elapsed, f"SSL valid, expires in {days_left} days"
        elif days_left > 0:
            return "WARNING", elapsed, f"SSL expires soon: {days_left} days"
        else:
            return "DOWN", elapsed, f"SSL certificate expired"

class TCPMonitor(BaseMonitor):
    async def check(self):
        start = datetime.utcnow()
        
        # Parse host:port from target
        parts = self.monitor.target.split(':')
        host = parts[0]
        port = int(parts[1]) if len(parts) > 1 else 80
        
        loop = asyncio.get_event_loop()
        
        def tcp_connect():
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            result = sock.connect_ex((host, port))
            sock.close()
            return result
        
        result = await loop.run_in_executor(None, tcp_connect)
        elapsed = (datetime.utcnow() - start).total_seconds() * 1000
        
        if result == 0:
            return "UP", elapsed, f"TCP port {port} open"
        else:
            return "DOWN", elapsed, f"TCP port {port} closed"

class HeartbeatMonitor(BaseMonitor):
    async def check(self):
        from database import get_heartbeat
        
        heartbeat = await get_heartbeat(self.monitor.id)
        expected_interval = self.config.get('expected_interval', 300)  # 5 minutes default
        
        if not heartbeat or not heartbeat.last_ping_at:
            return "DOWN", 0, "No heartbeat received yet"
        
        time_since_ping = (datetime.utcnow() - heartbeat.last_ping_at).total_seconds()
        
        if time_since_ping <= expected_interval:
            return "UP", 0, f"Last ping {int(time_since_ping)}s ago"
        elif time_since_ping <= expected_interval * 2:
            return "WARNING", 0, f"Late heartbeat: {int(time_since_ping)}s ago"
        else:
            return "DOWN", 0, f"Heartbeat missing: {int(time_since_ping)}s ago"

class DomainMonitor(BaseMonitor):
    async def check(self):
        start = datetime.utcnow()
        domain = self.monitor.target
        
        loop = asyncio.get_event_loop()
        
        def check_domain():
            try:
                # This is a simplified check - in production you'd use whois
                # For demo purposes, we'll just verify DNS resolution
                dns.resolver.resolve(domain, 'A')
                return True, "Domain resolves"
            except Exception as e:
                return False, str(e)
        
        success, message = await loop.run_in_executor(None, check_domain)
        elapsed = (datetime.utcnow() - start).total_seconds() * 1000
        
        if success:
            # Simulate expiry check (in real scenario, use whois)
            return "UP", elapsed, f"Domain active: {message}"
        else:
            return "DOWN", elapsed, f"Domain check failed: {message}"

class CronMonitor(BaseMonitor):
    async def check(self):
        """Cron monitors work like heartbeats - job must ping within expected window"""
        from database import get_heartbeat
        
        heartbeat = await get_heartbeat(self.monitor.id)
        expected_interval = self.config.get('expected_interval', 3600)  # 1 hour default
        grace_period = self.config.get('grace_period', 300)  # 5 min grace
        
        if not heartbeat or not heartbeat.last_ping_at:
            return "DOWN", 0, "No execution ping received yet"
        
        time_since_ping = (datetime.utcnow() - heartbeat.last_ping_at).total_seconds()
        
        if time_since_ping <= expected_interval + grace_period:
            return "UP", 0, f"Last execution {int(time_since_ping)}s ago"
        else:
            return "DOWN", 0, f"Cron job overdue: {int(time_since_ping)}s ago"

# Monitor factory
def create_monitor(monitor):
    monitor_types = {
        'http': HTTPMonitor,
        'keyword': KeywordMonitor,
        'json': JSONValueMonitor,
        'ssl': SSLMonitor,
        'tcp': TCPMonitor,
        'heartbeat': HeartbeatMonitor,
        'domain': DomainMonitor,
        'cron': CronMonitor,
    }
    
    monitor_class = monitor_types.get(monitor.type)
    if not monitor_class:
        raise ValueError(f"Unknown monitor type: {monitor.type}")
    
    return monitor_class(monitor, timeout=monitor.timeout, retries=monitor.retries)
