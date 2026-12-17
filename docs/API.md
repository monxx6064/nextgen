# NextGen Market AI — REST & WebSocket API Reference

All endpoints under `/api/v1/*` (except `/api/v1/auth/register`, `/api/v1/auth/login`, `/api/v1/auth/refresh`) require `Authorization: Bearer <access_token>`.

## REST Endpoints
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| GET | `/health` | Service health, provider status, `order_execution_enabled: false` |
| POST | `/api/v1/auth/register` | Create user account (PBKDF2-SHA256 password hash) |
| POST | `/api/v1/auth/login` | Obtain JWT access & refresh tokens |
| POST | `/api/v1/auth/refresh` | Rotate JWT access & refresh tokens |
| GET | `/api/v1/auth/me` | Current authenticated user profile |
| GET | `/api/v1/market/overview` | Indian indices, global markets, breadth & stats with freshness status |
| GET | `/api/v1/market/indices` | NIFTY 50, BANK NIFTY, FINNIFTY, MIDCAP, India VIX |
| GET | `/api/v1/market/quote/{symbol}` | Quote with LTP, OHLC, VWAP, depth, timestamp & source |
| GET | `/api/v1/market/candles/{symbol}` | OHLCV candles (`1m`, `3m`, `5m`, `15m`, `30m`, `1h`, `1d`) |
| GET | `/api/v1/market/volume/{symbol}` | Volume intelligence (RVOL, OBV, A/D, breakout/divergence alerts) |
| GET | `/api/v1/signals` | Rule-based AI signals for NIFTY, BANK NIFTY & NSE stocks |
| GET | `/api/v1/signals/{symbol}` | Detailed signal for a specific symbol |
| GET | `/api/v1/signals/history` | Historical signal log |
| GET | `/api/v1/screener` | Dynamic NSE stock screener with 14 filters |
| GET | `/api/v1/stocks/{symbol}/analysis` | Full technical, Pivot/CPR, ORB, volume & signal analysis |
| GET | `/api/v1/options/chain/{symbol}` | Licensed option-chain analytics (returns `DATA_UNAVAILABLE` if unconfigured) |
| GET | `/api/v1/news` | Verified market news with sentiment, sector & Gujarati summary |
| GET | `/api/v1/institutional/fii-dii` | FII/DII institutional activity (official exchange vs. estimate) |
| GET / POST | `/api/v1/strategies` | List catalog & save custom strategies |
| POST | `/api/v1/backtest/run` | Run zero-lookahead historical backtest with NSE cost model |
| GET | `/api/v1/portfolio` | Virtual paper portfolio summary & open risk exposure |
| POST | `/api/v1/portfolio/paper-trade` | Log a simulated paper trade (no live broker order) |
| GET / POST | `/api/v1/alerts` | List & create Signal/Price/Volume/Breakout/SL/Target alerts |

## WebSockets
Pass `?token=<access_token>` as a query parameter:
- `WS /ws/market`
- `WS /ws/signals`
- `WS /ws/notifications`
