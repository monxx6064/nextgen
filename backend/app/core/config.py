from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "NextGen Market AI")
    app_env: str = os.getenv("APP_ENV", "development")
    debug: bool = os.getenv("DEBUG", "false").lower() == "true"
    timezone: str = os.getenv("TIMEZONE", "Asia/Kolkata")
    currency: str = os.getenv("CURRENCY", "INR")
    default_language: str = os.getenv("DEFAULT_LANGUAGE", "en")

    # Safety invariant: Order execution is strictly disabled across the entire platform.
    order_execution_enabled: bool = False

    # Auth & JWT
    jwt_secret_key: str = os.getenv("JWT_SECRET_KEY", "dev-only-change-in-production-nextgen-secret")
    jwt_refresh_secret_key: str = os.getenv("JWT_REFRESH_SECRET_KEY", "dev-only-change-in-production-refresh-secret")
    jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    refresh_token_expire_days: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

    # CORS & Rate Limiting
    cors_origins: List[str] = field(
        default_factory=lambda: [
            o.strip()
            for o in os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
            if o.strip()
        ]
    )
    rate_limit_rpm: int = int(os.getenv("RATE_LIMIT_REQUESTS_PER_MINUTE", "120"))

    # Database & Redis
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://nextgen_user:nextgen_dev_pass@localhost:5432/nextgen_market_ai",
    )
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # Market Data Provider
    market_data_provider: str = os.getenv("MARKET_DATA_PROVIDER", "none")
    licensed_provider_name: str = os.getenv("LICENSED_PROVIDER_NAME", "")
    licensed_provider_base_url: str = os.getenv("LICENSED_PROVIDER_BASE_URL", "")
    licensed_provider_ws_url: str = os.getenv("LICENSED_PROVIDER_WS_URL", "")
    licensed_provider_api_key: str = os.getenv("LICENSED_PROVIDER_API_KEY", "")
    historical_data_dir: str = os.getenv("HISTORICAL_DATA_DIR", "")

    # Optional Broker Market-Data-Only Adapter
    optional_broker_name: str = os.getenv("OPTIONAL_BROKER_NAME", "")
    optional_broker_api_key: str = os.getenv("OPTIONAL_BROKER_API_KEY", "")

    # Optional AI Provider
    ai_model_provider: str = os.getenv("AI_MODEL_PROVIDER", "none")
    ai_model_api_key: str = os.getenv("AI_MODEL_API_KEY", "")
    ai_model_name: str = os.getenv("AI_MODEL_NAME", "")


settings = Settings()
