# NextGen Market AI

**Indian Stock Market Intelligence & AI Trading Signals Platform (NSE India | INR | Asia/Kolkata | English + Gujarati)**

> **Trading Mode: SIGNALS ONLY — Live Order Execution is STRICTLY DISABLED.**
> No broker account is required. Market prices, volume, OI, option chains, news, and backtest metrics are **never fabricated**; when no licensed data feed is configured, every view and API response explicitly reports `DATA_UNAVAILABLE`.

## Key Modules
- **Frontend (`frontend/`)**: Next.js 14 (App Router), TypeScript, Tailwind CSS, Lightweight Charts, Lucide Icons, Android/Desktop Responsive PWA (`manifest.json` + `sw.js`), Dark/Light mode, English & Gujarati (`ગુજરાતી`) toggle.
- **Backend (`backend/`)**: Python FastAPI, WebSockets (`/ws/market`, `/ws/signals`, `/ws/notifications`), JWT Access/Refresh Auth, Rate Limiting, Audit Logging, Redis caching with TTL fallback.
- **Quantitative Engines**:
  - Technical Indicators: EMA 9/20/50/200, RSI 14, MACD, VWAP, ATR, ADX, Bollinger Bands, Supertrend, Volume SMA, Relative Volume, OBV, Accumulation/Distribution, Pivots, CPR, ORB.
  - AI-Assisted Rule-Based Signal Engine (`STRONG BUY` to `STRONG SELL`) with 15 structured fields and `RULE_BASED_SCORE` transparency.
  - Dynamic NSE Stock Screener (14 built-in filters + search & sort).
  - Strategy Lab (8 strategies) & Historical Backtesting Engine with full NSE India statutory cost model (Brokerage, Exchange Txn, STT, GST 18%, SEBI Fee, Stamp Duty, Slippage) and zero look-ahead bias.
  - Paper Trading Portfolio Simulator & Custom Alerts.
- **Database (`database/`)**: PostgreSQL 16 schema covering all 23 tables (`schema.sql`) + Alembic migrations.
- **Infrastructure (`infrastructure/`, `docker-compose.yml`)**: Docker, Docker Compose, Nginx reverse proxy, health checks.

## Quick Start (Beginner-Friendly)
See [`docs/SETUP.md`](docs/SETUP.md) for full step-by-step instructions.

```bash
cp .env.example .env
docker compose up --build
```
- Frontend Terminal: `http://localhost:3000`
- Backend API Docs (Swagger): `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/health`

## Running Automated Tests
```bash
cd backend
PYTHONPATH=. python3 -m unittest discover -s tests -v
```
