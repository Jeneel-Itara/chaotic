# 🏗️ ARCHITECTURE OVERVIEW

## System Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                         FastAPI Application                      │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────────┐  │
│  │   Routes     │  │     Auth     │  │   Jinja2 Templates  │  │
│  │  (main.py)   │  │  (auth.py)   │  │   (templates/)      │  │
│  └──────────────┘  └──────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Database Layer                              │
│                      (database.py)                               │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              SQLAlchemy + aiosqlite                      │   │
│  │  ┌──────┐  ┌──────────┐  ┌─────────┐  ┌──────────┐     │   │
│  │  │Users │  │ Monitors │  │ Results │  │Incidents │     │   │
│  │  └──────┘  └──────────┘  └─────────┘  └──────────┘     │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Monitor Scheduler                           │
│                      (scheduler.py)                              │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │        Async Task Manager (Asyncio)                      │   │
│  │                                                          │   │
│  │  Monitor 1 ──┐                                          │   │
│  │  Monitor 2 ──┤ Parallel Execution                       │   │
│  │  Monitor 3 ──┤ (No Threads!)                            │   │
│  │  ...         │                                          │   │
│  │  Monitor N ──┘                                          │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Monitor Engine                              │
│                      (monitors.py)                               │
│                                                                  │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐               │
│  │    HTTP    │  │  Keyword   │  │    JSON    │               │
│  └────────────┘  └────────────┘  └────────────┘               │
│                                                                  │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐               │
│  │    SSL     │  │    TCP     │  │ Heartbeat  │               │
│  └────────────┘  └────────────┘  └────────────┘               │
│                                                                  │
│  ┌────────────┐  ┌────────────┐                                │
│  │   Domain   │  │    Cron    │                                │
│  └────────────┘  └────────────┘                                │
└─────────────────────────────────────────────────────────────────┘
```

## Request Flow

### 1. Dashboard Access
```
User → /
  ↓
Auth Middleware → Check Session Cookie
  ↓
Dashboard Template → Render HTML
  ↓
JavaScript → Fetch /api/monitors
  ↓
Database → Query all monitors + latest results
  ↓
JSON Response → Auto-refresh every 10s
```

### 2. Public Status Page
```
User → /status
  ↓
NO AUTH CHECK (public route)
  ↓
Status Template → Render HTML
  ↓
JavaScript → Fetch /api/status
  ↓
Database → Query monitors (limited data)
  ↓
JSON Response → Auto-refresh every 30s
```

### 3. Monitor Check Cycle
```
Scheduler → Create Task for Monitor
  ↓
Monitor Engine → Execute Check (async)
  ↓
Retries (if needed) → Up to 3 attempts
  ↓
Database → Save Result
  ↓
Alert Logic → Check failure count
  ↓
Create/Resolve Incident (if threshold met)
  ↓
Sleep → Wait for next interval
  ↓
Repeat
```

## Authentication Flow

```
┌──────────────────────────────────────────────────────────┐
│ 1. User submits login form                               │
│    POST /login (username, password)                      │
└──────────────────────────────────────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────────────┐
│ 2. Verify credentials                                    │
│    - Query user from database                            │
│    - bcrypt.checkpw(password, hash)                      │
└──────────────────────────────────────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────────────┐
│ 3. Create signed session token                           │
│    - URLSafeTimedSerializer                              │
│    - Payload: {"username": "admin"}                      │
└──────────────────────────────────────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────────────┐
│ 4. Set secure HTTP-only cookie                           │
│    - Cookie name: "uptime_session"                       │
│    - Max age: 7 days                                     │
│    - SameSite: lax                                       │
└──────────────────────────────────────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────────────┐
│ 5. Redirect to dashboard                                 │
│    Location: /                                           │
└──────────────────────────────────────────────────────────┘
```

## Incident Detection Algorithm

```python
# Pseudo-code
for each monitor check:
    result = execute_monitor()
    save_result(result)
    
    if result.status == "DOWN":
        failure_count[monitor_id] += 1
        
        if failure_count[monitor_id] == failure_threshold:
            create_incident(monitor_id)
            send_alert()  # Future: email/webhook
    
    elif result.status == "UP":
        if failure_count[monitor_id] >= failure_threshold:
            resolve_incident(monitor_id)
        
        failure_count[monitor_id] = 0
```

## Database Schema Details

```sql
-- Users (bcrypt hashed passwords)
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR(50) UNIQUE,
    password_hash VARCHAR(255),
    created_at DATETIME
);

-- Monitors (all types)
CREATE TABLE monitors (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100),
    type VARCHAR(50),  -- http, keyword, json, ssl, tcp, heartbeat, domain, cron
    target VARCHAR(500),
    interval INTEGER,   -- seconds between checks
    timeout INTEGER,    -- seconds before timeout
    retries INTEGER,    -- retry attempts
    failure_threshold INTEGER,  -- failures before incident
    config TEXT,        -- JSON config for monitor-specific settings
    created_at DATETIME
);

-- Check results
CREATE TABLE monitor_results (
    id INTEGER PRIMARY KEY,
    monitor_id INTEGER REFERENCES monitors(id),
    status VARCHAR(20),  -- UP, DOWN, WARNING
    response_time FLOAT, -- milliseconds
    checked_at DATETIME,
    message TEXT
);

-- Incidents (outages)
CREATE TABLE incidents (
    id INTEGER PRIMARY KEY,
    monitor_id INTEGER REFERENCES monitors(id),
    started_at DATETIME,
    resolved_at DATETIME,
    duration_seconds INTEGER
);

-- Heartbeat tracking
CREATE TABLE heartbeats (
    id INTEGER PRIMARY KEY,
    monitor_id INTEGER REFERENCES monitors(id) UNIQUE,
    last_ping_at DATETIME
);
```

## Monitor Type Details

### HTTP Monitor
```python
- Target: https://example.com
- Checks: Status code 200-399
- Measures: Response time in ms
- Retries: On network errors
```

### Keyword Monitor
```python
- Target: https://example.com
- Config: {"keyword": "Welcome"}
- Checks: Keyword in response body
- Use case: Content verification
```

### JSON Monitor
```python
- Target: https://api.example.com/status
- Config: {"json_path": "status.health", "expected_value": "ok"}
- Checks: JSON path matches value
- Use case: API health checks
```

### SSL Monitor
```python
- Target: https://example.com
- Checks: Certificate expiration
- Alerts: 30 days before expiry
- Uses: OpenSSL
```

### TCP Monitor
```python
- Target: example.com:443
- Checks: Port is open
- Uses: Socket connection
- Use case: Database, Redis, etc.
```

### Heartbeat Monitor
```python
- Target: heartbeat://service-name
- Config: {"expected_interval": 300}
- Passive: Waits for external ping
- Endpoint: POST /api/heartbeat/{id}
```

### Domain Monitor
```python
- Target: example.com
- Checks: DNS resolution
- Future: WHOIS expiry check
- Use case: Domain monitoring
```

### Cron Monitor
```python
- Target: cron://job-name
- Config: {"expected_interval": 3600, "grace_period": 300}
- Passive: Waits for job completion ping
- Use case: Backup jobs, reports
```

## Performance Characteristics

```
Single Process Architecture:
├── No threads (asyncio only)
├── Event loop for concurrency
├── SQLite connection pooling
└── Efficient memory usage

Scalability:
├── 30-50 monitors: Excellent
├── 100+ monitors: Good (may need tuning)
├── 500+ monitors: Consider multi-process

Bottlenecks:
├── SQLite write locks (rare)
├── Network I/O (handled by async)
└── Chart rendering (client-side)
```

## Security Model

```
Authentication:
├── Bcrypt password hashing (cost factor 12)
├── Signed session tokens (itsdangerous)
├── HTTP-only cookies
├── 7-day session expiry
└── No plaintext passwords

Authorization:
├── Single-user system
├── Protected routes: Dashboard, API
├── Public routes: Status page, heartbeat
└── Session middleware

Future Enhancements:
├── Rate limiting
├── CSRF protection
├── API keys for heartbeats
└── Multi-user with roles
```

---

This architecture provides a solid foundation for a production-ready uptime monitoring system while maintaining hackathon simplicity and speed.
