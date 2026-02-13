# 🧪 TESTING GUIDE

## Quick Test Checklist

After starting the application, verify these features:

### ✅ Installation & Startup
- [ ] Dependencies installed without errors
- [ ] Application starts on port 8000
- [ ] Database created (uptime.db file exists)
- [ ] 30 demo monitors loaded
- [ ] Scheduler starts successfully

### ✅ Authentication
- [ ] Login page accessible at http://localhost:8000/login
- [ ] Can login with admin/admin123
- [ ] Redirected to dashboard after login
- [ ] Cannot access dashboard without login
- [ ] Logout works and redirects to login

### ✅ Dashboard
- [ ] Dashboard loads with monitor grid
- [ ] Status badges show (UP/DOWN/WARNING)
- [ ] Uptime percentages display
- [ ] Response times show
- [ ] Auto-refresh works (watch status updates)
- [ ] "View Details" links work

### ✅ Monitor Details
- [ ] Chart renders with response times
- [ ] Recent checks table shows data
- [ ] Metrics cards display correctly
- [ ] Incident table appears (if incidents exist)
- [ ] Back to dashboard link works

### ✅ Public Status Page
- [ ] Accessible at http://localhost:8000/status
- [ ] No login required
- [ ] Shows overall system status
- [ ] Individual monitor status visible
- [ ] Auto-refresh works

### ✅ Monitor Types
- [ ] HTTP monitors showing UP status
- [ ] Broken link showing DOWN status
- [ ] SSL monitors checking certificates
- [ ] TCP monitors checking ports
- [ ] Keyword monitors working
- [ ] JSON monitors validating responses

## Detailed Testing Scenarios

### Scenario 1: New User Login
```bash
# 1. Open browser
http://localhost:8000

# 2. Should redirect to /login

# 3. Enter credentials
Username: admin
Password: admin123

# 4. Click "Sign In"

# Expected: Redirect to dashboard with monitors visible
```

### Scenario 2: Monitor Lifecycle
```bash
# 1. Wait for checks to run (monitor console output)
# You should see output like:
✓ [http] Google: UP (142ms) - HTTP 200
✓ [http] GitHub: UP (231ms) - HTTP 200
✗ [http] Broken Link: DOWN - Error: Connection failed

# 2. Refresh dashboard
# Status should update automatically

# 3. Click on a monitor
# Should see detailed view with chart
```

### Scenario 3: Incident Detection
```bash
# The "Broken Link" monitor will fail repeatedly
# After 3 consecutive failures, you should see:

🚨 INCIDENT CREATED: Broken Link (failed 3 times)

# In dashboard, this monitor will show:
# - Red "DOWN" status
# - "🚨 Active Incident" badge
# - Lower uptime percentage
```

### Scenario 4: Heartbeat Monitoring
```bash
# 1. Find heartbeat monitor ID (check dashboard, usually ID 22)

# 2. Send heartbeat ping
curl -X POST http://localhost:8000/api/heartbeat/22

# 3. Expected response:
{
  "status": "ok",
  "timestamp": "recorded"
}

# 4. Check monitor status
# Should show "UP" with message like "Last ping 5s ago"

# 5. Wait 6+ minutes without pinging
# Monitor should show "DOWN" with "Heartbeat missing: 360s ago"
```

### Scenario 5: Public Status Page
```bash
# 1. Logout or open incognito window

# 2. Navigate to:
http://localhost:8000/status

# 3. Expected:
# - No login required
# - Overall system status visible
# - All monitors listed
# - Clean, read-only view

# 4. Try to access dashboard:
http://localhost:8000

# Expected: Redirect to login
```

## API Testing with cURL

### Test Login
```bash
# Login and get session cookie
curl -c cookies.txt -X POST http://localhost:8000/login \
  -d "username=admin&password=admin123" \
  -L

# Check if redirected to dashboard
curl -b cookies.txt http://localhost:8000 | grep "Dashboard"
```

### Test Protected API
```bash
# With authentication
curl -b cookies.txt http://localhost:8000/api/monitors | jq '.[0]'

# Without authentication (should fail)
curl http://localhost:8000/api/monitors
# Expected: Redirect to /login
```

### Test Public API
```bash
# Public status (no auth needed)
curl http://localhost:8000/api/status | jq '.[0]'
```

### Test Heartbeat
```bash
# Send heartbeat
curl -X POST http://localhost:8000/api/heartbeat/22 | jq

# Expected:
{
  "status": "ok",
  "timestamp": "recorded"
}
```

## Python Testing Script

```python
#!/usr/bin/env python3
import requests
import time

BASE_URL = "http://localhost:8000"

def test_login():
    print("Testing login...")
    session = requests.Session()
    
    # Login
    response = session.post(f"{BASE_URL}/login", data={
        'username': 'admin',
        'password': 'admin123'
    })
    
    assert response.status_code == 200
    assert 'uptime_session' in session.cookies
    print("✓ Login successful")
    
    return session

def test_dashboard(session):
    print("Testing dashboard...")
    response = session.get(f"{BASE_URL}/")
    assert response.status_code == 200
    assert 'Dashboard' in response.text
    print("✓ Dashboard accessible")

def test_api_monitors(session):
    print("Testing monitors API...")
    response = session.get(f"{BASE_URL}/api/monitors")
    data = response.json()
    
    assert len(data) > 0
    assert 'monitor' in data[0]
    assert 'latest' in data[0]
    print(f"✓ Found {len(data)} monitors")

def test_public_status():
    print("Testing public status...")
    response = requests.get(f"{BASE_URL}/api/status")
    data = response.json()
    
    assert response.status_code == 200
    assert len(data) > 0
    print(f"✓ Public status accessible ({len(data)} monitors)")

def test_heartbeat():
    print("Testing heartbeat...")
    response = requests.post(f"{BASE_URL}/api/heartbeat/22")
    data = response.json()
    
    assert response.status_code == 200
    assert data['status'] == 'ok'
    print("✓ Heartbeat ping successful")

if __name__ == "__main__":
    print("🧪 Running tests...\n")
    
    try:
        session = test_login()
        test_dashboard(session)
        test_api_monitors(session)
        test_public_status()
        test_heartbeat()
        
        print("\n✅ All tests passed!")
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
    except Exception as e:
        print(f"\n❌ Error: {e}")
```

## Load Testing

### Simple Load Test
```python
#!/usr/bin/env python3
import requests
import concurrent.futures
import time

def make_request(session):
    response = session.get("http://localhost:8000/api/status")
    return response.status_code

# Login once
session = requests.Session()
session.post("http://localhost:8000/login", data={
    'username': 'admin',
    'password': 'admin123'
})

# Concurrent requests
start = time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
    futures = [executor.submit(make_request, session) for _ in range(100)]
    results = [f.result() for f in concurrent.futures.as_completed(futures)]

elapsed = time.time() - start
success = sum(1 for r in results if r == 200)

print(f"Completed 100 requests in {elapsed:.2f}s")
print(f"Success rate: {success}/100")
print(f"Avg response time: {elapsed/100*1000:.0f}ms")
```

## Monitor-Specific Tests

### HTTP Monitor Test
```bash
# Should be UP
curl -s -o /dev/null -w "%{http_code}" https://www.google.com
# Expected: 200

# Should be DOWN
curl -s -o /dev/null -w "%{http_code}" https://thissitedoesnotexist12345.com
# Expected: Connection error
```

### Keyword Monitor Test
```bash
# Check if keyword exists
curl https://github.com | grep -q "code"
echo $?
# Expected: 0 (found)
```

### JSON Monitor Test
```bash
# Check JSON value
curl -s https://jsonplaceholder.typicode.com/posts/1 | jq .userId
# Expected: 1
```

### SSL Monitor Test
```bash
# Check SSL certificate
echo | openssl s_client -connect www.google.com:443 2>/dev/null | \
  openssl x509 -noout -dates
# Expected: Certificate validity dates
```

### TCP Monitor Test
```bash
# Check if port is open
nc -zv 8.8.8.8 53
# Expected: Connection succeeded
```

## Troubleshooting Tests

### Test 1: Database Connection
```python
import sqlite3
conn = sqlite3.connect('uptime.db')
cursor = conn.cursor()
cursor.execute("SELECT COUNT(*) FROM monitors")
print(f"Monitors in DB: {cursor.fetchone()[0]}")
conn.close()
```

### Test 2: Check Running Monitors
```bash
# Look for monitor check output in console
# You should see lines like:
✓ [http] Google: UP (142.5ms) - HTTP 200
```

### Test 3: Verify Session Cookie
```bash
# Login and inspect cookie
curl -v -c - http://localhost:8000/login \
  -d "username=admin&password=admin123" 2>&1 | \
  grep -i "set-cookie"
# Expected: uptime_session cookie
```

### Test 4: Check Database File
```bash
# Verify database was created
ls -lh uptime.db

# Check tables
sqlite3 uptime.db ".tables"
# Expected: users, monitors, monitor_results, incidents, heartbeats
```

## Expected Console Output

When running correctly, you should see:
```
🚀 Initializing database...
📦 Loading demo data...
✓ Created: Google
✓ Created: GitHub
...
✓ Demo data loaded successfully
🔧 Starting scheduler...
🚀 Starting scheduler with 30 monitors
✓ All monitors started
INFO:     Uvicorn running on http://0.0.0.0:8000
✓ [http] Google: UP (142.5ms) - HTTP 200
✓ [http] GitHub: UP (231.2ms) - HTTP 200
✗ [http] Broken Link: DOWN (0ms) - Error: Name or service not known
```

## Performance Benchmarks

### Expected Performance
```
Monitor Types:
- HTTP checks: 100-500ms
- TCP checks: 10-100ms
- SSL checks: 200-800ms
- Keyword checks: 100-600ms
- JSON checks: 100-500ms
- Heartbeat checks: <10ms (passive)

Dashboard Load:
- Initial load: <1s
- API requests: <200ms
- Chart rendering: <500ms

Database Queries:
- Get all monitors: <50ms
- Get results: <100ms
- Calculate uptime: <150ms
```

## Common Issues & Solutions

### Issue: Port 8000 already in use
```bash
# Solution: Change port in main.py
# Line 145: uvicorn.run("main:app", host="0.0.0.0", port=8001)
```

### Issue: Database locked
```bash
# Solution: Stop all instances and delete DB
pkill -f "python main.py"
rm uptime.db
python main.py
```

### Issue: Login not working
```bash
# Solution: Check database has user
sqlite3 uptime.db "SELECT * FROM users;"
# Should show admin user
```

### Issue: Monitors not running
```bash
# Solution: Check console for scheduler output
# You should see regular check messages
```

---

**Complete testing coverage for your uptime monitor!** 🧪
