"""Single-account local demo authentication; not a production identity provider."""
import hashlib
import hmac
import os
import secrets
import time
from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/auth", tags=["auth"])
COOKIE = "operion_session"
TTL = 8 * 3600
# Ephemeral signing key invalidates sessions on restart; set a shared secret for multiple workers.
KEY = os.getenv("OPERION_SESSION_SECRET", "").encode() or secrets.token_bytes(32)

def same(a, b):
    return hmac.compare_digest(a.encode(), b.encode())

def valid_credentials(username, password):
    return same(username, os.getenv("OPERION_USERNAME", "demo")) & same(
        password, os.getenv("OPERION_PASSWORD", "operion-demo"))

def issue():
    payload = f"{int(time.time()) + TTL}.{secrets.token_hex(16)}"
    return payload + "." + hmac.new(KEY, payload.encode(), hashlib.sha256).hexdigest()

def valid_session(token):
    try:
        expires, nonce, signature = token.split(".")
        expected = hmac.new(KEY, f"{expires}.{nonce}".encode(), hashlib.sha256).hexdigest()
        return int(expires) > time.time() and same(signature, expected)
    except (ValueError, AttributeError):
        return False

class Login(BaseModel):
    username: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=1, max_length=256)

@router.post("/login")
def login(data: Login, request: Request, response: Response):
    if request.headers.get("X-Operion-Request") != "1":
        raise HTTPException(403, "Missing request protection header")
    if not valid_credentials(data.username, data.password):
        raise HTTPException(401, "Invalid credentials")
    response.set_cookie(COOKIE, issue(), max_age=TTL, httponly=True, samesite="strict",
                        secure=os.getenv("OPERION_SECURE_COOKIE", "0") == "1", path="/")
    return {"username": data.username}

@router.get("/session")
def session():
    return {"username": os.getenv("OPERION_USERNAME", "demo")}

@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(COOKIE, path="/", httponly=True, samesite="strict",
                           secure=os.getenv("OPERION_SECURE_COOKIE", "0") == "1")
    return {"status": "signed_out"}

async def auth_middleware(request: Request, call_next):
    path = request.url.path
    if path.startswith("/api/") and path not in ("/api/health", "/api/auth/login"):
        if not valid_session(request.cookies.get(COOKIE)):
            return JSONResponse({"detail": "Authentication required"}, status_code=401)
        if request.method not in ("GET", "HEAD", "OPTIONS") and request.headers.get("X-Operion-Request") != "1":
            return JSONResponse({"detail": "Missing request protection header"}, status_code=403)
    response = await call_next(request)
    if path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response
