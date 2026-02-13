# 🚀 Lightweight Uptime Monitor

A modern, async uptime monitoring system built for hackathons. Features 8 monitor types, SQLite storage, real-time dashboards, and minimal authentication.

## ✨ Features

- **8 Monitor Types**: HTTP, Keyword, JSON, SSL, TCP, Heartbeat, Domain, Cron
- **Async Architecture**: Handles 30-50 monitors efficiently
- **SQLite Backend**: Zero-config database
- **Alert System**: Automatic incident detection & resolution
- **Real-time Dashboard**: Auto-refreshing with Chart.js
- **Public Status Page**: No login required
- **Simple Authentication**: Single-user with bcrypt hashing
- **Dark Theme**: Modern, fluid UI with smooth animations

## 🏗️ Architecture

```
├── models.py          # SQLAlchemy models
├── database.py        # Async database operations
├── monitors.py        # 8 monitor implementations
├── scheduler.py       # Async task scheduler
├── auth.py           # Session-based authentication
├── main.py           # FastAPI application
├── demo_data.py      # Pre-loaded monitors
└── templates/        # Jinja2 templates
```

## 📦 Installation

### Prerequisites
- Python 3.11+
- pip

### Setup

```bash
# Clone or navigate to project directory
cd uptime-monitor

# Install dependencies
pip install -r requirements.txt
```

## 🚀 Quick Start

```bash
# Run the application
python main.py
```

The server will start on `http://localhost:8000`

### Default Credentials
- **Username**: `admin`
- **Password**: `admin123`

## 📊 Monitor Types

### 1. HTTP Status Monitor
Checks HTTP status codes and measures latency.
```python
Target: https://example.com
```

### 2. Keyword Monitor
Verifies specific text exists in HTTP response.
```python
Target: https://example.com
Config: {"keyword": "Welcome"}
```

### 3. JSON Value Monitor
Validates JSON API responses.
```python
Target: https://api.example.com/data
Config: {"json_path": "status", "expected_value": "ok"}
```

### 4. SSL Certificate Monitor
Tracks SSL certificate expiration.
```python
Target: https://example.com
Alerts: 30 days before expiry
```

### 5. TCP Port Monitor
Checks if TCP ports are open.
```python
Target: example.com:443
```

### 6. Heartbeat Monitor
Waits for external pings.
```python
Target: heartbeat://service-name
Config: {"expected_interval": 300}
Ping: POST /api/heartbeat/{monitor_id}
```

### 7. Domain Monitor
Verifies domain DNS resolution.
```python
Target: example.com
```

### 8. Cron Job Monitor
Tracks scheduled job execution.
```python
Target: cron://job-name
Config: {"expected_interval": 3600, "grace_period": 300}
Ping: POST /api/heartbeat/{monitor_id}
```

## 🔐 Authentication

### Login Flow
1. Navigate to `/login`
2. Enter credentials (default: admin/admin123)
3. Session cookie created (7-day expiry)
4. Access protected dashboard

### Protected Routes
- `/` - Dashboard
- `/monitor/{id}` - Monitor details
- `/api/monitors` - Monitor data API

### Public Routes
- `/login` - Login page
- `/status` - Public status page
- `/api/status` - Public status API
- `/api/heartbeat/{id}` - Heartbeat ping

## 📈 Dashboard Features

### Main Dashboard (`/`)
- Grid layout of all monitors
- Real-time status indicators
- 24-hour uptime percentage
- Response time metrics
- Active incident badges
- Auto-refresh every 10 seconds

### Monitor Detail (`/monitor/{id}`)
- Animated response time chart
- Incident timeline
- Recent check history
- Key metrics
- Smooth Chart.js visualizations

### Public Status (`/status`)
- Clean, read-only view
- Overall system status
- Individual service status
- No authentication required
- Auto-refresh every 30 seconds

## 🚨 Alert System

### Incident Logic
1. Monitor fails check → Increment failure count
2. Reaches `failure_threshold` (default: 3) → Create incident
3. Monitor recovers → Reset count, resolve incident
4. Track duration and timeline

### Failure Tracking
```python
failure_threshold = 3  # Consecutive failures before alert
retries = 3           # Retry attempts per check
interval = 60         # Check interval in seconds
```

## 🎨 UI Design

### Color Scheme
- **Background**: Dark navy (#0a0e27)
- **Cards**: Deep purple (#1e1b4b)
- **Accent**: Indigo gradient (#818cf8 → #c4b5fd)
- **Success**: Green (#4ade80)
- **Error**: Red (#f87171)
- **Warning**: Yellow (#fbbf24)

### Features
- Smooth CSS transitions
- Animated charts
- Hover effects
- Responsive grid layout
- Fade-in animations
- Rounded corners & soft shadows

## 🔧 Configuration

### Environment Variables
```bash
SECRET_KEY=your-secret-key-here  # For session signing
```

### Monitor Settings
```python
interval = 60          # Check every 60 seconds
timeout = 10          # 10 second timeout
retries = 3           # 3 retry attempts
failure_threshold = 3 # Alert after 3 failures
```

## 📊 Demo Data

The system auto-loads 30 demo monitors on first run:

- 10 HTTP monitors (Google, GitHub, etc.)
- 1 Failing URL (for testing)
- 2 Keyword monitors
- 2 JSON API monitors
- 3 SSL certificate monitors
- 3 TCP port monitors
- 1 Heartbeat monitor
- 1 Cron monitor
- 2 Domain monitors
- 5 Additional HTTP monitors

## 🔄 Database Schema

### Users
```sql
id, username, password_hash, created_at
```

### Monitors
```sql
id, name, type, target, interval, timeout, 
retries, failure_threshold, config, created_at
```

### MonitorResults
```sql
id, monitor_id, status, response_time, 
checked_at, message
```

### Incidents
```sql
id, monitor_id, started_at, resolved_at, 
duration_seconds
```

### Heartbeats
```sql
id, monitor_id, last_ping_at
```

## 🛠️ API Endpoints

### Authentication Required
```
GET  /                      - Dashboard
GET  /monitor/{id}          - Monitor details
GET  /api/monitors          - Monitor data JSON
POST /logout                - Logout
```

### Public Access
```
GET  /login                 - Login page
POST /login                 - Login submit
GET  /status                - Public status page
GET  /api/status            - Public status JSON
POST /api/heartbeat/{id}    - Heartbeat ping
```

## 🔍 How It Works

### Startup Sequence
1. Initialize SQLite database
2. Create default admin user
3. Load demo data (if empty)
4. Start async scheduler
5. Launch monitors in parallel

### Monitor Execution
1. Scheduler creates async task per monitor
2. Each monitor runs on its interval
3. Results saved to database
4. Alerts processed
5. Incidents created/resolved

### UI Updates
1. Dashboard polls `/api/monitors` every 10s
2. Status page polls `/api/status` every 30s
3. Charts render with Chart.js
4. Smooth CSS transitions

## 🎯 Performance

- **Async I/O**: All monitors run concurrently
- **SQLite**: Fast local storage
- **No Threads**: Pure asyncio scheduler
- **Efficient**: Handles 30-50 monitors easily
- **Low Memory**: Single process design

## 🚫 What's NOT Included

- Multi-user support
- User registration
- OAuth/JWT
- Docker containerization
- External queues
- Email notifications
- Webhooks
- Mobile app

## 📝 Notes

- **Security**: Change SECRET_KEY in production
- **Password**: Change default admin password
- **Database**: SQLite file created as `uptime.db`
- **Sessions**: 7-day cookie expiration
- **Heartbeats**: External services ping via POST

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Change port in main.py
uvicorn.run("main:app", host="0.0.0.0", port=8001)
```

### Database Locked
```bash
# Stop all instances, delete uptime.db, restart
rm uptime.db
python main.py
```

### Monitor Not Running
```bash
# Check scheduler logs in console
# Verify monitor configuration
```

## 📜 License

MIT License - Built for hackathons

## 🙏 Credits

Built with:
- FastAPI
- SQLAlchemy
- Chart.js
- HTTPX
- Bcrypt

---

**Happy Monitoring! 🎉**
