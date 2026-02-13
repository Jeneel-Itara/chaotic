# 🚀 QUICK START GUIDE

## Installation & Running (3 commands)

```bash
cd uptime-monitor

pip install -r requirements.txt

python main.py
```

## Access the Application

- **Dashboard**: http://localhost:8000
- **Login**: `admin` / `admin123`
- **Public Status**: http://localhost:8000/status

## What You'll See

1. **30 Pre-loaded Monitors** including:
   - Google, GitHub, Stack Overflow, Reddit, etc.
   - One failing URL (for testing incidents)
   - SSL certificate monitors
   - TCP port monitors
   - Heartbeat & Cron monitors

2. **Real-time Dashboard**
   - Auto-refreshes every 10 seconds
   - Shows status, uptime %, response time
   - Active incident alerts

3. **Beautiful Charts**
   - Click any monitor to see details
   - Animated response time graphs
   - Incident timeline

4. **Public Status Page**
   - No login required
   - Clean, read-only view
   - Perfect for sharing

## Key Features

✅ **8 Monitor Types**: HTTP, Keyword, JSON, SSL, TCP, Heartbeat, Domain, Cron
✅ **Async Scheduler**: Efficient parallel execution
✅ **Auto Alerts**: Incident tracking with auto-resolve
✅ **SQLite Storage**: Zero configuration
✅ **Session Auth**: Secure bcrypt password hashing
✅ **Dark Theme**: Modern, fluid UI
✅ **Real-time Updates**: No page refreshes needed

## Testing Heartbeats

```bash
# Find heartbeat monitor ID in dashboard (usually ID 22)
curl -X POST http://localhost:8000/api/heartbeat/22
```

## Architecture Highlights

- **Single Process**: No Docker, no external services
- **Pure Async**: All monitors run concurrently
- **Modular Design**: Clean separation of concerns
- **Production Ready**: Proper error handling, retries, timeouts

## File Structure

```
uptime-monitor/
├── main.py              # FastAPI app & routes
├── models.py            # SQLAlchemy models
├── database.py          # Async DB operations
├── monitors.py          # 8 monitor types
├── scheduler.py         # Async task scheduler
├── auth.py             # Session authentication
├── demo_data.py        # 30 pre-loaded monitors
├── templates/          # Jinja2 HTML templates
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── monitor_detail.html
│   └── status.html
├── requirements.txt    # Dependencies
└── README.md          # Full documentation
```

## Stopping the Server

Press `Ctrl+C` in the terminal

## Troubleshooting

**Port in use?**
Edit `main.py` line 145, change port from 8000 to 8001

**Database issues?**
Delete `uptime.db` and restart

**Import errors?**
Make sure you're in the uptime-monitor directory

---

**That's it! You now have a fully functional uptime monitoring system running in under 2 minutes.** 🎉
