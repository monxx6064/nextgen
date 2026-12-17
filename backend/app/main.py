from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.logging_config import configure_logging
from app.core.rate_limiter import SlidingWindowRateLimiter
from app.providers.base import now_ist_iso
from app.providers.registry import active_provider
from app.websocket.routes import router as ws_router

configure_logging()
rate_limiter = SlidingWindowRateLimiter(max_requests=settings.rate_limit_rpm, window_seconds=60)

app = FastAPI(
    title="NextGen Market AI API",
    description="Indian Stock Market Intelligence & AI Trading Signals Platform (Signals Only — Order Execution Strictly Disabled).",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-CSRF-Token"],
)


@app.middleware("http")
async def security_and_rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host if request.client else "unknown"
    allowed, remaining = rate_limiter.allow(client_ip)
    if not allowed:
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded. Please retry shortly."},
        )
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["X-RateLimit-Remaining"] = str(remaining)
    response.headers["X-Trading-Mode"] = "SIGNALS_ONLY_NO_EXECUTION"
    return response


@app.get("/health", tags=["Health"])
def health_check() -> dict:
    return {
        "status": "ok",
        "app": settings.app_name,
        "timezone": settings.timezone,
        "currency": settings.currency,
        "trading_mode": "SIGNALS_ONLY",
        "order_execution_enabled": False,
        "market_data_provider": active_provider.health(),
        "timestamp": now_ist_iso(),
    }


app.include_router(api_router, prefix="/api/v1")
app.include_router(ws_router)
