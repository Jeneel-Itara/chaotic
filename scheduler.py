import asyncio
from datetime import datetime
from monitors import create_monitor
from database import (
    get_all_monitors, 
    save_result, 
    create_incident, 
    resolve_incident,
    get_monitor_results
)

class MonitorScheduler:
    def __init__(self):
        self.running = False
        self.tasks = {}
        self.failure_counts = {}  # Track consecutive failures
    
    async def check_monitor(self, monitor):
        """Execute a single monitor check"""
        try:
            monitor_instance = create_monitor(monitor)
            status, response_time, message = await monitor_instance.execute()
            
            # Save result
            await save_result(monitor.id, status, response_time, message)
            
            # Handle alerts
            await self.handle_alerts(monitor, status)
            
            print(f"✓ [{monitor.type}] {monitor.name}: {status} ({response_time}ms) - {message}")
            
        except Exception as e:
            print(f"✗ Error checking {monitor.name}: {e}")
            await save_result(monitor.id, "DOWN", None, f"Scheduler error: {str(e)}")
            await self.handle_alerts(monitor, "DOWN")
    
    async def handle_alerts(self, monitor, status):
        """Handle incident tracking based on consecutive failures"""
        monitor_id = monitor.id
        
        if status == "DOWN":
            # Increment failure count
            self.failure_counts[monitor_id] = self.failure_counts.get(monitor_id, 0) + 1
            
            # Create incident if threshold reached
            if self.failure_counts[monitor_id] == monitor.failure_threshold:
                await create_incident(monitor_id)
                print(f"🚨 INCIDENT CREATED: {monitor.name} (failed {monitor.failure_threshold} times)")
        
        elif status == "UP":
            # Reset failure count and resolve incident
            previous_failures = self.failure_counts.get(monitor_id, 0)
            self.failure_counts[monitor_id] = 0
            
            if previous_failures >= monitor.failure_threshold:
                await resolve_incident(monitor_id)
                print(f"✅ INCIDENT RESOLVED: {monitor.name}")
    
    async def monitor_loop(self, monitor):
        """Loop for individual monitor"""
        while self.running:
            try:
                # Check if monitor is still enabled
                from database import get_monitor
                current_monitor = await get_monitor(monitor.id)
                
                if not current_monitor or not current_monitor.enabled:
                    # Monitor disabled or deleted, stop this loop
                    break
                
                await self.check_monitor(current_monitor)
                await asyncio.sleep(current_monitor.interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Error in monitor loop for {monitor.name}: {e}")
                await asyncio.sleep(monitor.interval)
    
    async def start(self):
        """Start monitoring all enabled monitors"""
        self.running = True
        monitors = await get_all_monitors()
        
        # Filter to only enabled monitors
        enabled_monitors = [m for m in monitors if m.enabled]
        
        print(f"🚀 Starting scheduler with {len(enabled_monitors)} enabled monitors (out of {len(monitors)} total)")
        
        for monitor in enabled_monitors:
            task = asyncio.create_task(self.monitor_loop(monitor))
            self.tasks[monitor.id] = task
        
        print("✓ All enabled monitors started")
    
    async def stop(self):
        """Stop all monitoring tasks"""
        self.running = False
        for task in self.tasks.values():
            task.cancel()
        
        await asyncio.gather(*self.tasks.values(), return_exceptions=True)
        self.tasks.clear()
        print("✓ Scheduler stopped")
    
    async def reload(self):
        """Reload monitors (stop and start)"""
        print("🔄 Reloading monitors...")
        await self.stop()
        await asyncio.sleep(1)
        await self.start()
    
    async def start_monitor(self, monitor_id: int):
        """Start a single monitor"""
        from database import get_monitor
        monitor = await get_monitor(monitor_id)
        
        if monitor and monitor.enabled:
            # Stop existing task if running
            if monitor_id in self.tasks:
                self.tasks[monitor_id].cancel()
                try:
                    await self.tasks[monitor_id]
                except asyncio.CancelledError:
                    pass
            
            # Start new task
            task = asyncio.create_task(self.monitor_loop(monitor))
            self.tasks[monitor_id] = task
            print(f"✓ Started monitor: {monitor.name}")
    
    async def stop_monitor(self, monitor_id: int):
        """Stop a single monitor"""
        if monitor_id in self.tasks:
            self.tasks[monitor_id].cancel()
            try:
                await self.tasks[monitor_id]
            except asyncio.CancelledError:
                pass
            del self.tasks[monitor_id]
            print(f"✓ Stopped monitor ID: {monitor_id}")

# Global scheduler instance
scheduler = MonitorScheduler()
