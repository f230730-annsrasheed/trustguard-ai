import logging
import time
from collections import defaultdict, deque

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.config import get_settings

settings = get_settings()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("trustguard")
app = FastAPI(title=settings.app_name, version="1.0.0", docs_url="/docs")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list, allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])
requests_by_ip: dict[str, deque[float]] = defaultdict(deque)


@app.middleware("http")
async def request_controls(request: Request, call_next):
    started = time.monotonic()
    ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    bucket = requests_by_ip[ip]
    while bucket and bucket[0] < now - settings.rate_limit_window_seconds:
        bucket.popleft()
    if len(bucket) >= settings.rate_limit_requests:
        return JSONResponse(status_code=429, content={"detail": "Too many requests. Please try again shortly."})
    bucket.append(now)
    content_length = int(request.headers.get("content-length", "0") or 0)
    upload_limit = settings.max_image_count * settings.max_image_size_mb * 1024 * 1024 + 100_000
    request_limit = upload_limit if request.url.path == "/api/v1/extract/images" else settings.max_conversation_characters + 10_000
    if content_length > request_limit:
        return JSONResponse(status_code=413, content={"detail": "Request is too large."})
    response = await call_next(request)
    logger.info("request_complete method=%s path=%s status=%s latency_ms=%s", request.method, request.url.path, response.status_code, round((time.monotonic() - started) * 1000))
    return response


@app.exception_handler(Exception)
async def unhandled_error(request: Request, exc: Exception):
    logger.exception("unhandled_error path=%s type=%s", request.url.path, type(exc).__name__)
    return JSONResponse(status_code=500, content={"detail": "Analysis could not be completed safely. Please try again."})


@app.get("/health")
async def health():
    return {"status": "ok", "service": "trustguard-api", "analysis_mode": "hybrid-ready" if settings.qwen_api_key else "rule-based"}


app.include_router(router)
