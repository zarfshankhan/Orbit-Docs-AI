from datetime import datetime, timedelta, timezone
from fastapi import Depends, Header, HTTPException, status
from jose import jwt, JWTError
from aiapi.config import get_settings

settings = get_settings()

def verify_api_key(x_api_key: str | None = Header(default=None)) -> str:
    if not x_api_key or x_api_key not in settings.parsed_api_keys():
        raise HTTPException(status_code=401, detail={"code":"invalid_api_key","message":"A valid API key is required."})
    return settings.parsed_api_keys()[x_api_key]

def create_access_token(role: str) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_minutes)
    payload = {"sub": role, "role": role, "exp": expires}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)

def get_current_role(authorization: str | None = Header(default=None)) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail={"code":"missing_token","message":"Bearer token required."})
    token = authorization.split(" ", 1)[1]
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        role = payload.get("role")
        if role not in {"reader", "editor", "admin"}:
            raise ValueError("invalid role")
        return role
    except (JWTError, ValueError):
        raise HTTPException(status_code=401, detail={"code":"invalid_token","message":"Invalid or expired token."})

def require_roles(*allowed: str):
    def dependency(role: str = Depends(get_current_role)):
        if role not in allowed:
            raise HTTPException(status_code=403, detail={"code":"forbidden","message":"You do not have permission to perform this action."})
        return role
    return dependency
