import uuid
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

async def request_id_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response

async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    detail = exc.detail
    if isinstance(detail, dict) and "code" in detail:
        body = detail
    else:
        body = {"code": "http_error", "message": str(detail)}
    body["request_id"] = getattr(request.state, "request_id", "unknown")
    return JSONResponse(status_code=exc.status_code, content={"error": body})

async def unhandled_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": {
            "code": "internal_error",
            "message": "An unexpected server error occurred.",
            "request_id": getattr(request.state, "request_id", "unknown")
        }}
    )
