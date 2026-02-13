from fastapi import Request, HTTPException, status
from fastapi.responses import RedirectResponse
from itsdangerous import URLSafeTimedSerializer
import os

# Secret key for session signing
SECRET_KEY = os.environ.get("SECRET_KEY", "hackathon-uptime-monitor-secret-key-change-in-prod")
SESSION_COOKIE_NAME = "uptime_session"

serializer = URLSafeTimedSerializer(SECRET_KEY)

def create_session(username: str) -> str:
    """Create a signed session token"""
    return serializer.dumps({"username": username})

def verify_session(token: str) -> dict:
    """Verify and decode session token"""
    try:
        # Max age: 7 days
        data = serializer.loads(token, max_age=7*24*60*60)
        return data
    except Exception:
        return None

def get_current_user(request: Request) -> str:
    """Get current logged-in user from session"""
    token = request.cookies.get(SESSION_COOKIE_NAME)
    if not token:
        return None
    
    session_data = verify_session(token)
    if session_data:
        return session_data.get("username")
    return None

def require_auth(request: Request):
    """Dependency to require authentication"""
    user = get_current_user(request)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_302_FOUND,
            headers={"Location": "/login"}
        )
    return user
