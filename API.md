# 📡 API DOCUMENTATION & USAGE EXAMPLES

## Table of Contents
- [Authentication](#authentication)
- [Protected Endpoints](#protected-endpoints)
- [Public Endpoints](#public-endpoints)
- [Heartbeat API](#heartbeat-api)
- [Response Formats](#response-formats)
- [Code Examples](#code-examples)

## Authentication

### Login
```http
POST /login
Content-Type: application/x-www-form-urlencoded

username=admin&password=admin123
```

**Response**: Redirect to `/` with session cookie

**Cookie Format**:
```
Set-Cookie: uptime_session=<signed-token>; HttpOnly; Max-Age=604800; Path=/; SameSite=Lax
```

### Logout
```http
GET /logout
```

**Response**: Redirect to `/login`, cookie deleted

## Protected Endpoints

### Dashboard
```http
GET /
Cookie: uptime_session=<token>
```

**Response**: HTML dashboard page

### Monitor Detail
```http
GET /monitor/{monitor_id}
Cookie: uptime_session=<token>
```

**Response**: HTML monitor detail page with charts

### Get All Monitors (API)
```http
GET /api/monitors
Cookie: uptime_session=<token>
```

**Response**:
```json
[
  {
    "monitor": {
      "id": 1,
      "name": "Google",
      "type": "http",
      "target": "https://www.google.com",
      "interval": 60
    },
    "latest": {
      "status": "UP",
      "response_time": 142.5,
      "checked_at": "2024-02-13T10:30:00",
      "message": "HTTP 200"
    },
    "uptime": 99.8,
    "has_incident": false
  }
]
```

## Public Endpoints

### Public Status Page
```http
GET /status
```

**Response**: HTML status page (no authentication)

### Public Status API
```http
GET /api/status
```

**Response**:
```json
[
  {
    "monitor": {
      "id": 1,
      "name": "Google",
      "type": "http"
    },
    "latest": {
      "status": "UP",
      "response_time": 142.5,
      "checked_at": "2024-02-13T10:30:00"
    },
    "uptime": 99.8
  }
]
```

## Heartbeat API

### Send Heartbeat Ping
```http
POST /api/heartbeat/{monitor_id}
```

**Example**:
```bash
curl -X POST http://localhost:8000/api/heartbeat/22
```

**Response**:
```json
{
  "status": "ok",
  "timestamp": "recorded"
}
```

**Use Cases**:
- Backup job completion
- Cron job execution
- Service health ping
- Custom application monitoring

## Response Formats

### Monitor Object
```json
{
  "id": 1,
  "name": "Google",
  "type": "http",
  "target": "https://www.google.com",
  "interval": 60,
  "timeout": 10,
  "retries": 3,
  "failure_threshold": 3,
  "config": "{}"
}
```

### Result Object
```json
{
  "status": "UP",        // UP, DOWN, WARNING
  "response_time": 142.5, // milliseconds
  "checked_at": "2024-02-13T10:30:00",
  "message": "HTTP 200"
}
```

### Incident Object
```json
{
  "started_at": "2024-02-13T10:00:00",
  "resolved_at": "2024-02-13T10:15:00",
  "duration_seconds": 900
}
```

## Code Examples

### Python - Check Status
```python
import requests

# Login
session = requests.Session()
response = session.post('http://localhost:8000/login', data={
    'username': 'admin',
    'password': 'admin123'
})

# Get monitors
monitors = session.get('http://localhost:8000/api/monitors').json()

for item in monitors:
    monitor = item['monitor']
    latest = item['latest']
    uptime = item['uptime']
    
    print(f"{monitor['name']}: {latest['status']} ({uptime}% uptime)")
```

### Python - Send Heartbeat
```python
import requests
from datetime import datetime

def send_heartbeat(monitor_id):
    response = requests.post(f'http://localhost:8000/api/heartbeat/{monitor_id}')
    print(f"Heartbeat sent at {datetime.now()}: {response.json()}")

# Call after job completion
send_heartbeat(22)
```

### Bash - Heartbeat from Cron
```bash
#!/bin/bash

# Add to crontab: 0 * * * * /path/to/backup-script.sh

# Your backup logic here
pg_dump mydb > backup.sql

# Send heartbeat on success
curl -X POST http://localhost:8000/api/heartbeat/23
```

### JavaScript - Auto-refresh Dashboard
```javascript
async function refreshMonitors() {
    const response = await fetch('/api/monitors');
    const monitors = await response.json();
    
    monitors.forEach(item => {
        const status = item.latest?.status || 'UNKNOWN';
        const uptime = item.uptime.toFixed(2);
        
        console.log(`${item.monitor.name}: ${status} (${uptime}%)`);
    });
}

// Refresh every 10 seconds
setInterval(refreshMonitors, 10000);
```

### Node.js - Heartbeat Integration
```javascript
const axios = require('axios');

async function sendHeartbeat(monitorId) {
    try {
        const response = await axios.post(
            `http://localhost:8000/api/heartbeat/${monitorId}`
        );
        console.log('Heartbeat sent:', response.data);
    } catch (error) {
        console.error('Heartbeat failed:', error.message);
    }
}

// Example: Send heartbeat every 5 minutes
setInterval(() => sendHeartbeat(22), 5 * 60 * 1000);
```

## Integration Examples

### Docker Container Health Check
```dockerfile
FROM python:3.11

WORKDIR /app
COPY . .

HEALTHCHECK --interval=60s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://uptime-monitor:8000/api/heartbeat/24 || exit 1

CMD ["python", "app.py"]
```

### Systemd Service Monitor
```bash
#!/bin/bash
# /usr/local/bin/service-monitor.sh

SERVICE="nginx"
MONITOR_ID="25"
UPTIME_URL="http://localhost:8000/api/heartbeat"

if systemctl is-active --quiet $SERVICE; then
    curl -X POST "$UPTIME_URL/$MONITOR_ID"
fi
```

```ini
# /etc/systemd/system/service-monitor.timer
[Unit]
Description=Monitor Nginx Service

[Timer]
OnBootSec=5min
OnUnitActiveSec=5min

[Install]
WantedBy=timers.target
```

### GitHub Actions Integration
```yaml
name: Deploy and Heartbeat

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Deploy application
        run: ./deploy.sh
      
      - name: Send deployment heartbeat
        run: |
          curl -X POST ${{ secrets.UPTIME_MONITOR_URL }}/api/heartbeat/26
```

### AWS Lambda Function
```python
import json
import urllib.request

def lambda_handler(event, context):
    # Your lambda logic here
    process_data()
    
    # Send heartbeat
    monitor_id = 27
    url = f"http://your-uptime-monitor.com/api/heartbeat/{monitor_id}"
    
    urllib.request.urlopen(url, method='POST')
    
    return {
        'statusCode': 200,
        'body': json.dumps('Success')
    }
```

## Error Handling

### 401 Unauthorized
```json
{
  "detail": "Not authenticated"
}
```
**Solution**: Login at `/login` first

### 404 Not Found
```json
{
  "error": "Monitor not found"
}
```
**Solution**: Check monitor ID exists

### 400 Bad Request
```json
{
  "error": "Not a heartbeat/cron monitor"
}
```
**Solution**: Verify monitor type is heartbeat or cron

## Rate Limits

Currently no rate limits implemented. For production:
- Consider implementing rate limiting
- Use API keys for external services
- Add request throttling

## Best Practices

### 1. Heartbeat Intervals
```python
# Set realistic intervals based on job frequency
Config: {
    "expected_interval": 3600,  # Job runs every hour
    "grace_period": 300         # 5 min grace period
}
```

### 2. Monitor Timeouts
```python
# Adjust based on expected response time
timeout: 10  # 10 seconds for web services
timeout: 30  # 30 seconds for slow APIs
timeout: 2   # 2 seconds for internal services
```

### 3. Failure Thresholds
```python
# Balance between false alarms and real issues
failure_threshold: 3  # Good for 60s intervals
failure_threshold: 5  # Good for 30s intervals
failure_threshold: 2  # For critical services
```

### 4. Check Intervals
```python
# Match to service criticality
interval: 30   # Critical services
interval: 60   # Standard services
interval: 300  # Low-priority services
interval: 3600 # SSL/Domain checks
```

## Future API Enhancements

### Planned Features
- `POST /api/monitors` - Create monitors via API
- `PUT /api/monitors/{id}` - Update monitor settings
- `DELETE /api/monitors/{id}` - Delete monitors
- `GET /api/incidents` - Query incident history
- `POST /api/alerts` - Configure alert channels
- WebSocket support for real-time updates

### Authentication Enhancements
- API key authentication
- JWT tokens
- OAuth2 integration
- Multi-user support

---

**Full API documentation for your lightweight uptime monitor!** 🎉
