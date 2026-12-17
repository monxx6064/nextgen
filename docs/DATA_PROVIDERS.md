# Market Data Provider Integration Guide

NextGen Market AI works **without any broker account** by using a modular `MarketDataProvider` interface (`backend/app/providers/base.py`).

## Supported Modes (`MARKET_DATA_PROVIDER` in `.env`)
1. `none` (Default): Safe mode. All endpoints operate normally and display `DATA_UNAVAILABLE` rather than fabricating prices.
2. `historical_csv`: Reads verified OHLCV CSV files from `HISTORICAL_DATA_DIR` (`<SYMBOL>_<TIMEFRAME>.csv` with columns `timestamp,open,high,low,close,volume`). Automatically labels all data as `HISTORICAL_DATA`.
3. `licensed_api`: Connects to any NSE-authorized third-party market data vendor (e.g., TrueData, GlobalDatafeeds, Refinitiv) using `LICENSED_PROVIDER_BASE_URL`, `LICENSED_PROVIDER_WS_URL`, and `LICENSED_PROVIDER_API_KEY`.
4. `nse_delayed`: Delayed public NSE adapter interface with fail-closed error handling.
5. `optional_broker`: Read-only market data adapter stub (order placement is strictly unsupported).

## Strict Compliance Rules
- Never expose `LICENSED_PROVIDER_API_KEY` or broker tokens in `frontend/` or `NEXT_PUBLIC_*` variables.
- Option-chain OI, IV, PCR, Max Pain, and Greeks must come exclusively from a licensed NSE F&O data vendor.
