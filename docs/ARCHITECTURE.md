# NextGen Market AI — System Architecture

## Architectural Principles
1. **Signals-Only Safety Invariant**: Order execution routes and broker order-placement SDKs are intentionally absent from the codebase.
2. **Provider-Independent Market Data**: All market ingestion flows through `MarketDataProvider` (`backend/app/providers/base.py`), allowing hot-swapping between unconfigured safe mode, licensed third-party APIs, delayed NSE feeds, historical CSV archives, or optional read-only broker adapters.
3. **Zero Fabricated Data**: Missing quotes, volume (`None`, never `0`), option chains, news, and FII/DII figures fail closed with `DATA_UNAVAILABLE` and explicit source + IST timestamp metadata.
4. **Statistical Honesty**: Signal confidence scores are deterministic weighted rule scores (`RULE_BASED_SCORE`), never presented as calibrated probabilities until validated out-of-sample.

## High-Level Data Flow
```
Licensed Feed / Historical CSV -> MarketDataProvider -> TickProcessor (Validate + Dedupe)
  -> Redis Cache + PostgreSQL (market_ticks / market_candles)
  -> Indicator Engine (Pandas/NumPy) -> Signal & Volume Engine
  -> FastAPI REST (/api/v1/*) & WebSockets (/ws/*)
  -> Next.js Dark Trading Terminal (Desktop & Android PWA, EN + Gujarati)
```
