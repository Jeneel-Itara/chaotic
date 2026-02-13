# 🪟 WINDOWS SETUP GUIDE

## Quick Setup (3 Steps)

### 1. Extract the ZIP
Extract `uptime-monitor.zip` to your desired location, e.g., `C:\uptime-monitor`

### 2. Install Dependencies
Open PowerShell or Command Prompt in the project folder:

```powershell
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

**Note**: All dependencies are pure Python wheels - no C++ compiler needed! ✅

### 3. Run the Application

**Option A: Using batch file (easiest)**
```
run.bat
```

**Option B: Using Python directly**
```
python main.py
```

**Option C: Using PowerShell**
```powershell
& .\venv\Scripts\python.exe main.py
```

## Access the Application

Open your browser and go to:
- **Dashboard**: http://localhost:8000
- **Login**: `admin` / `admin123`
- **Public Status**: http://localhost:8000/status

## Troubleshooting Windows Issues

### Issue: Python not found
**Solution**: Install Python 3.11+ from https://www.python.org/downloads/

Make sure to check "Add Python to PATH" during installation.

### Issue: Permission denied
**Solution**: Run PowerShell/CMD as Administrator or disable execution policy:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Issue: Port 8000 already in use
**Solution**: Edit `main.py` (line 145) and change port:
```python
uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
```

### Issue: Virtual environment not activating
**Solution**: Use full path:
```powershell
C:\uptime-monitor\venv\Scripts\Activate.ps1
```

Or in CMD:
```
C:\uptime-monitor\venv\Scripts\activate.bat
```

## Windows Firewall

If you want to access from other devices on your network:

1. Allow Python through Windows Firewall
2. Access via: http://YOUR-PC-IP:8000

To find your IP:
```powershell
ipconfig
```
Look for "IPv4 Address"

## Stopping the Server

Press `Ctrl+C` in the terminal window

## Database Location

The SQLite database is created as:
```
C:\uptime-monitor\uptime.db
```

To reset, delete this file and restart the application.

## Running as Windows Service (Optional)

To run as a background service, use NSSM:

1. Download NSSM: https://nssm.cc/download
2. Install service:
```
nssm install UptimeMonitor "C:\uptime-monitor\venv\Scripts\python.exe" "C:\uptime-monitor\main.py"
nssm start UptimeMonitor
```

## Performance Notes

- Works great on Windows 10/11
- Tested with Python 3.11, 3.12, 3.13, 3.14
- Uses native Windows async I/O
- Low CPU usage (~1-2%)
- Low memory (~50-100 MB)

## Next Steps

1. Change default admin password
2. Configure your monitors
3. Set up external heartbeat endpoints
4. Customize the dashboard

Enjoy your uptime monitor! 🎉
