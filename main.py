from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import json

from database import (
    init_db, verify_user, get_all_monitors, get_monitor,
    get_monitor_results, get_uptime_percentage, get_monitor_incidents,
    get_monitor_status, update_heartbeat, create_monitor, update_monitor, delete_monitor
)
from auth import create_session, get_current_user, require_auth, SESSION_COOKIE_NAME
from scheduler import scheduler
from demo_data import load_demo_data

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    print("🚀 Initializing database...")
    await init_db()
    
    # Check if we need to load demo data
    monitors = await get_all_monitors()
    if len(monitors) == 0:
        print("📦 Loading demo data...")
        await load_demo_data()
    
    print("🔧 Starting scheduler...")
    await scheduler.start()
    
    yield
    
    # Shutdown
    print("🛑 Stopping scheduler...")
    await scheduler.stop()

app = FastAPI(title="Uptime Monitor", lifespan=lifespan)
templates = Jinja2Templates(directory="templates")

# Routes
@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, user: str = Depends(require_auth)):
    """Protected dashboard"""
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/monitors", response_class=HTMLResponse)
async def monitors_page(request: Request, user: str = Depends(require_auth)):
    """Protected monitors management page"""
    return templates.TemplateResponse("monitors.html", {"request": request})

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Login page"""
    # Redirect if already logged in
    user = get_current_user(request)
    if user:
        return RedirectResponse(url="/", status_code=302)
    
    return templates.TemplateResponse("login.html", {"request": request, "error": None})

@app.post("/login")
async def login(request: Request, username: str = Form(), password: str = Form()):
    """Handle login"""
    if await verify_user(username, password):
        response = RedirectResponse(url="/", status_code=302)
        session_token = create_session(username)
        response.set_cookie(
            key=SESSION_COOKIE_NAME,
            value=session_token,
            httponly=True,
            max_age=7*24*60*60,  # 7 days
            samesite="lax"
        )
        return response
    else:
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "error": "Invalid username or password"}
        )

@app.get("/logout")
async def logout():
    """Logout"""
    response = RedirectResponse(url="/login", status_code=302)
    response.delete_cookie(SESSION_COOKIE_NAME)
    return response

@app.get("/status", response_class=HTMLResponse)
async def public_status(request: Request):
    """Public status page - NO AUTH REQUIRED"""
    return templates.TemplateResponse("status.html", {"request": request})

@app.get("/monitor/{monitor_id}", response_class=HTMLResponse)
async def monitor_detail(request: Request, monitor_id: int, user: str = Depends(require_auth)):
    """Protected monitor detail page"""
    monitor = await get_monitor(monitor_id)
    if not monitor:
        return HTMLResponse(content="Monitor not found", status_code=404)
    
    results = await get_monitor_results(monitor_id, limit=50)
    incidents = await get_monitor_incidents(monitor_id, limit=10)
    uptime_24h = await get_uptime_percentage(monitor_id, hours=24)
    
    # Calculate average response time
    valid_results = [r for r in results if r.response_time]
    avg_response_time = sum(r.response_time for r in valid_results) / len(valid_results) if valid_results else 0
    
    # Get latest status
    latest_status = results[0].status.lower() if results else None
    
    # Prepare results for chart (JSON)
    results_json = json.dumps([{
        'checked_at': r.checked_at.isoformat(),
        'response_time': r.response_time or 0,
        'status': r.status
    } for r in results])
    
    return templates.TemplateResponse("monitor_detail.html", {
        "request": request,
        "monitor": monitor,
        "results": results,
        "incidents": incidents,
        "uptime_24h": round(uptime_24h, 2),
        "avg_response_time": round(avg_response_time, 0),
        "incident_count": len(incidents),
        "latest_status": latest_status,
        "results_json": results_json
    })

# API Routes
@app.get("/api/monitors")
async def api_monitors(user: str = Depends(require_auth)):
    """Get all monitors with status - Protected"""
    status_data = await get_monitor_status()
    
    return [{
        'monitor': {
            'id': item['monitor'].id,
            'name': item['monitor'].name,
            'type': item['monitor'].type,
            'target': item['monitor'].target,
            'interval': item['monitor'].interval,
            'timeout': item['monitor'].timeout,
            'retries': item['monitor'].retries,
            'failure_threshold': item['monitor'].failure_threshold,
            'enabled': item['monitor'].enabled,
            'config': item['monitor'].config
        },
        'latest': {
            'status': item['latest'].status,
            'response_time': item['latest'].response_time,
            'checked_at': item['latest'].checked_at.isoformat(),
            'message': item['latest'].message
        } if item['latest'] else None,
        'uptime': item['uptime'],
        'has_incident': item['has_incident']
    } for item in status_data]

@app.get("/api/status")
async def api_status():
    """Get status for public page - NO AUTH REQUIRED"""
    status_data = await get_monitor_status()
    
    return [{
        'monitor': {
            'id': item['monitor'].id,
            'name': item['monitor'].name,
            'type': item['monitor'].type
        },
        'latest': {
            'status': item['latest'].status,
            'response_time': item['latest'].response_time,
            'checked_at': item['latest'].checked_at.isoformat()
        } if item['latest'] else None,
        'uptime': item['uptime']
    } for item in status_data]

@app.post("/api/heartbeat/{monitor_id}")
async def heartbeat_ping(monitor_id: int):
    """Heartbeat ping endpoint - NO AUTH for external services"""
    monitor = await get_monitor(monitor_id)
    if not monitor:
        return JSONResponse(content={"error": "Monitor not found"}, status_code=404)
    
    if monitor.type not in ['heartbeat', 'cron']:
        return JSONResponse(content={"error": "Not a heartbeat/cron monitor"}, status_code=400)
    
    await update_heartbeat(monitor_id)
    return {"status": "ok", "timestamp": "recorded"}

# Monitor Management Routes (Protected)
@app.post("/api/monitors/create")
async def api_create_monitor(request: Request, user: str = Depends(require_auth)):
    """Create a new monitor"""
    data = await request.json()
    
    try:
        monitor = await create_monitor(
            name=data.get('name'),
            monitor_type=data.get('type'),
            target=data.get('target'),
            interval=data.get('interval', 60),
            timeout=data.get('timeout', 10),
            retries=data.get('retries', 3),
            failure_threshold=data.get('failure_threshold', 3),
            config=data.get('config', {})
        )
        
        # Start monitoring this new monitor
        await scheduler.start_monitor(monitor.id)
        
        return {
            "success": True,
            "monitor_id": monitor.id,
            "message": "Monitor created successfully"
        }
    except Exception as e:
        return JSONResponse(
            content={"success": False, "error": str(e)},
            status_code=400
        )

@app.put("/api/monitors/{monitor_id}")
async def api_update_monitor(monitor_id: int, request: Request, user: str = Depends(require_auth)):
    """Update a monitor"""
    data = await request.json()
    
    try:
        monitor = await update_monitor(monitor_id, **data)
        
        if not monitor:
            return JSONResponse(
                content={"success": False, "error": "Monitor not found"},
                status_code=404
            )
        
        # Restart monitor if it's enabled
        if monitor.enabled:
            await scheduler.start_monitor(monitor.id)
        else:
            await scheduler.stop_monitor(monitor.id)
        
        return {"success": True, "message": "Monitor updated successfully"}
    except Exception as e:
        return JSONResponse(
            content={"success": False, "error": str(e)},
            status_code=400
        )

@app.post("/api/monitors/{monitor_id}/toggle")
async def api_toggle_monitor(monitor_id: int, user: str = Depends(require_auth)):
    """Toggle monitor enabled/disabled status"""
    monitor = await get_monitor(monitor_id)
    
    if not monitor:
        return JSONResponse(
            content={"success": False, "error": "Monitor not found"},
            status_code=404
        )
    
    new_status = 0 if monitor.enabled else 1
    await update_monitor(monitor_id, enabled=new_status)
    
    # Start or stop the monitor
    if new_status:
        await scheduler.start_monitor(monitor_id)
    else:
        await scheduler.stop_monitor(monitor_id)
    
    return {
        "success": True,
        "enabled": bool(new_status),
        "message": "Monitor paused" if not new_status else "Monitor resumed"
    }

@app.delete("/api/monitors/{monitor_id}")
async def api_delete_monitor(monitor_id: int, user: str = Depends(require_auth)):
    """Delete a monitor"""
    # Stop the monitor first
    await scheduler.stop_monitor(monitor_id)
    
    # Delete from database
    success = await delete_monitor(monitor_id)
    
    if success:
        return {"success": True, "message": "Monitor deleted successfully"}
    else:
        return JSONResponse(
            content={"success": False, "error": "Monitor not found"},
            status_code=404
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
