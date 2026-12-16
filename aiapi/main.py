import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from aiapi.config import get_settings
from aiapi.database import create_db_and_tables
from aiapi.errors import request_id_middleware, http_exception_handler, unhandled_exception_handler
from starlette.exceptions import HTTPException as StarletteHTTPException
from aiapi.routers import auth, questions, documents, reports, stream

settings = get_settings()
limiter = Limiter(key_func=get_remote_address, default_limits=[f"{settings.rate_limit_per_minute}/minute"])
app = FastAPI(title=settings.app_name, version="1.0.0",
              description="Production-style document-grounded AI backend API.")
app.state.limiter = limiter
app.middleware("http")(request_id_middleware)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)

@app.on_event("startup")
def startup():
    create_db_and_tables()

@app.get("/health", tags=["system"])
def health():
    return {"status":"ok"}

@app.get("/ready", tags=["system"])
def ready():
    try:
        from aiapi.database import engine
        with engine.connect() as conn:
            conn.exec_driver_sql("SELECT 1")
        return {"status":"ready","database":"connected"}
    except Exception:
        return JSONResponse(status_code=503, content={"status":"not_ready","database":"unavailable"})

app.include_router(auth.router, prefix=settings.api_v1_prefix)
app.include_router(questions.router, prefix=settings.api_v1_prefix)
app.include_router(documents.router, prefix=settings.api_v1_prefix)
app.include_router(reports.router, prefix=settings.api_v1_prefix)
app.include_router(stream.router, prefix=settings.api_v1_prefix)
