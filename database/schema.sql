-- =============================================================================
-- NEXTGEN MARKET AI - PostgreSQL Database Schema
-- Timezone: Asia/Kolkata | Currency: INR | Mode: Signals Only (No Order Execution)
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. users
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) NOT NULL UNIQUE,
    full_name VARCHAR(150) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(32) NOT NULL DEFAULT 'analyst' CHECK (role IN ('viewer', 'analyst', 'admin')),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2. user_settings
CREATE TABLE IF NOT EXISTS user_settings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    language VARCHAR(10) NOT NULL DEFAULT 'en' CHECK (language IN ('en', 'gu')),
    theme VARCHAR(16) NOT NULL DEFAULT 'dark' CHECK (theme IN ('dark', 'light')),
    default_timeframe VARCHAR(10) NOT NULL DEFAULT '15m',
    notifications_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    browser_notifications BOOLEAN NOT NULL DEFAULT FALSE,
    signal_weights_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3. watchlists
CREATE TABLE IF NOT EXISTS watchlists (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    is_default BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. market_symbols
CREATE TABLE IF NOT EXISTS market_symbols (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(40) NOT NULL UNIQUE,
    exchange VARCHAR(16) NOT NULL DEFAULT 'NSE',
    name VARCHAR(200) NOT NULL,
    instrument_type VARCHAR(32) NOT NULL DEFAULT 'EQUITY' CHECK (instrument_type IN ('EQUITY', 'INDEX', 'FUTURES', 'OPTIONS', 'GLOBAL')),
    sector VARCHAR(100),
    isin VARCHAR(24),
    lot_size INTEGER NOT NULL DEFAULT 1,
    tick_size NUMERIC(10, 4) NOT NULL DEFAULT 0.05,
    is_nifty50 BOOLEAN NOT NULL DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 5. watchlist_symbols
CREATE TABLE IF NOT EXISTS watchlist_symbols (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    watchlist_id UUID NOT NULL REFERENCES watchlists(id) ON DELETE CASCADE,
    symbol_id INTEGER NOT NULL REFERENCES market_symbols(id) ON DELETE CASCADE,
    sort_order INTEGER NOT NULL DEFAULT 0,
    added_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (watchlist_id, symbol_id)
);

-- 6. market_ticks
CREATE TABLE IF NOT EXISTS market_ticks (
    id BIGSERIAL PRIMARY KEY,
    symbol VARCHAR(40) NOT NULL,
    exchange VARCHAR(16) NOT NULL DEFAULT 'NSE',
    ltp NUMERIC(14, 4) NOT NULL,
    open_price NUMERIC(14, 4),
    high_price NUMERIC(14, 4),
    low_price NUMERIC(14, 4),
    prev_close NUMERIC(14, 4),
    volume BIGINT,
    vwap NUMERIC(14, 4),
    bid_price NUMERIC(14, 4),
    ask_price NUMERIC(14, 4),
    market_depth_json JSONB,
    source VARCHAR(80) NOT NULL,
    data_status VARCHAR(32) NOT NULL DEFAULT 'DELAYED_DATA',
    tick_timestamp TIMESTAMPTZ NOT NULL,
    received_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_market_ticks_symbol_ts ON market_ticks(symbol, tick_timestamp DESC);

-- 7. market_candles
CREATE TABLE IF NOT EXISTS market_candles (
    id BIGSERIAL PRIMARY KEY,
    symbol VARCHAR(40) NOT NULL,
    exchange VARCHAR(16) NOT NULL DEFAULT 'NSE',
    timeframe VARCHAR(10) NOT NULL CHECK (timeframe IN ('1m', '3m', '5m', '15m', '30m', '1h', '1d')),
    candle_time TIMESTAMPTZ NOT NULL,
    open NUMERIC(14, 4) NOT NULL,
    high NUMERIC(14, 4) NOT NULL,
    low NUMERIC(14, 4) NOT NULL,
    close NUMERIC(14, 4) NOT NULL,
    volume BIGINT,
    vwap NUMERIC(14, 4),
    source VARCHAR(80) NOT NULL,
    data_status VARCHAR(32) NOT NULL DEFAULT 'HISTORICAL_DATA',
    UNIQUE (symbol, exchange, timeframe, candle_time)
);
CREATE INDEX IF NOT EXISTS idx_market_candles_lookup ON market_candles(symbol, timeframe, candle_time DESC);

-- 8. market_snapshots
CREATE TABLE IF NOT EXISTS market_snapshots (
    id BIGSERIAL PRIMARY KEY,
    snapshot_type VARCHAR(40) NOT NULL,
    payload_json JSONB NOT NULL,
    source VARCHAR(80) NOT NULL,
    data_status VARCHAR(32) NOT NULL,
    captured_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 9. technical_indicators
CREATE TABLE IF NOT EXISTS technical_indicators (
    id BIGSERIAL PRIMARY KEY,
    symbol VARCHAR(40) NOT NULL,
    timeframe VARCHAR(10) NOT NULL,
    candle_time TIMESTAMPTZ NOT NULL,
    ema_9 NUMERIC(14, 4),
    ema_20 NUMERIC(14, 4),
    ema_50 NUMERIC(14, 4),
    ema_200 NUMERIC(14, 4),
    rsi_14 NUMERIC(8, 4),
    macd NUMERIC(14, 6),
    macd_signal NUMERIC(14, 6),
    macd_hist NUMERIC(14, 6),
    vwap NUMERIC(14, 4),
    atr_14 NUMERIC(14, 4),
    adx_14 NUMERIC(8, 4),
    bb_upper NUMERIC(14, 4),
    bb_middle NUMERIC(14, 4),
    bb_lower NUMERIC(14, 4),
    supertrend NUMERIC(14, 4),
    supertrend_direction SMALLINT,
    volume_sma_20 NUMERIC(18, 2),
    relative_volume NUMERIC(10, 4),
    obv NUMERIC(20, 2),
    computed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (symbol, timeframe, candle_time)
);

-- 10. ai_signals
CREATE TABLE IF NOT EXISTS ai_signals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    symbol VARCHAR(40) NOT NULL,
    direction VARCHAR(16) NOT NULL CHECK (direction IN ('STRONG BUY', 'BUY', 'HOLD', 'SELL', 'STRONG SELL')),
    current_price NUMERIC(14, 4) NOT NULL,
    entry_zone_low NUMERIC(14, 4) NOT NULL,
    entry_zone_high NUMERIC(14, 4) NOT NULL,
    stop_loss NUMERIC(14, 4) NOT NULL,
    target_1 NUMERIC(14, 4) NOT NULL,
    target_2 NUMERIC(14, 4) NOT NULL,
    target_3 NUMERIC(14, 4) NOT NULL,
    risk_reward_ratio NUMERIC(8, 2) NOT NULL,
    confidence_score NUMERIC(5, 2) NOT NULL,
    confidence_type VARCHAR(32) NOT NULL DEFAULT 'RULE_BASED_SCORE',
    timeframe VARCHAR(10) NOT NULL,
    generated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL,
    technical_explanation TEXT NOT NULL,
    invalidation_condition TEXT NOT NULL,
    indicator_snapshot_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    data_source VARCHAR(80) NOT NULL,
    data_status VARCHAR(32) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE INDEX IF NOT EXISTS idx_ai_signals_symbol_active ON ai_signals(symbol, is_active, generated_at DESC);

-- 11. signal_history
CREATE TABLE IF NOT EXISTS signal_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    signal_id UUID REFERENCES ai_signals(id) ON DELETE SET NULL,
    symbol VARCHAR(40) NOT NULL,
    direction VARCHAR(16) NOT NULL,
    timeframe VARCHAR(10) NOT NULL,
    entry_price NUMERIC(14, 4),
    outcome_status VARCHAR(32) NOT NULL DEFAULT 'EXPIRED',
    exit_price NUMERIC(14, 4),
    notes TEXT,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 12. market_news
CREATE TABLE IF NOT EXISTS market_news (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    headline TEXT NOT NULL,
    source VARCHAR(120) NOT NULL,
    category VARCHAR(64) NOT NULL,
    original_url TEXT NOT NULL UNIQUE,
    published_at TIMESTAMPTZ NOT NULL,
    verified_status VARCHAR(24) NOT NULL DEFAULT 'UNVERIFIED' CHECK (verified_status IN ('VERIFIED', 'UNVERIFIED')),
    impact_sentiment VARCHAR(16) NOT NULL DEFAULT 'NEUTRAL' CHECK (impact_sentiment IN ('BULLISH', 'BEARISH', 'NEUTRAL')),
    affected_sectors JSONB NOT NULL DEFAULT '[]'::jsonb,
    potential_market_impact TEXT,
    gujarati_summary TEXT,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_market_news_pub ON market_news(published_at DESC);

-- 13. institutional_activity
CREATE TABLE IF NOT EXISTS institutional_activity (
    id BIGSERIAL PRIMARY KEY,
    trade_date DATE NOT NULL,
    segment VARCHAR(40) NOT NULL CHECK (segment IN ('FII_CASH', 'DII_CASH', 'FII_INDEX_FUTURES', 'FII_INDEX_OPTIONS')),
    buy_value_cr NUMERIC(14, 2),
    sell_value_cr NUMERIC(14, 2),
    net_value_cr NUMERIC(14, 2),
    data_classification VARCHAR(32) NOT NULL CHECK (data_classification IN ('OFFICIAL_EXCHANGE', 'ESTIMATE', 'UNAVAILABLE')),
    source VARCHAR(120) NOT NULL,
    published_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (trade_date, segment, source)
);

-- 14. strategies
CREATE TABLE IF NOT EXISTS strategies (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(120) NOT NULL,
    strategy_type VARCHAR(64) NOT NULL,
    symbols_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    timeframe VARCHAR(10) NOT NULL DEFAULT '15m',
    stop_loss_pct NUMERIC(6, 3) NOT NULL DEFAULT 1.0,
    target_pct NUMERIC(6, 3) NOT NULL DEFAULT 2.0,
    min_risk_reward NUMERIC(6, 2) NOT NULL DEFAULT 2.0,
    is_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 15. strategy_conditions
CREATE TABLE IF NOT EXISTS strategy_conditions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    strategy_id UUID NOT NULL REFERENCES strategies(id) ON DELETE CASCADE,
    indicator_name VARCHAR(64) NOT NULL,
    operator VARCHAR(24) NOT NULL,
    threshold_value NUMERIC(14, 4),
    params_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    weight NUMERIC(6, 3) NOT NULL DEFAULT 1.0,
    is_enabled BOOLEAN NOT NULL DEFAULT TRUE
);

-- 16. backtest_runs
CREATE TABLE IF NOT EXISTS backtest_runs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    strategy_id UUID REFERENCES strategies(id) ON DELETE SET NULL,
    symbol VARCHAR(40) NOT NULL,
    timeframe VARCHAR(10) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    initial_capital NUMERIC(16, 2) NOT NULL,
    data_source VARCHAR(120) NOT NULL,
    total_trades INTEGER NOT NULL DEFAULT 0,
    winning_trades INTEGER NOT NULL DEFAULT 0,
    losing_trades INTEGER NOT NULL DEFAULT 0,
    win_rate_pct NUMERIC(6, 2) NOT NULL DEFAULT 0,
    net_pnl NUMERIC(16, 2) NOT NULL DEFAULT 0,
    gross_profit NUMERIC(16, 2) NOT NULL DEFAULT 0,
    gross_loss NUMERIC(16, 2) NOT NULL DEFAULT 0,
    total_charges NUMERIC(14, 2) NOT NULL DEFAULT 0,
    max_drawdown_pct NUMERIC(8, 2) NOT NULL DEFAULT 0,
    profit_factor NUMERIC(10, 4),
    avg_risk_reward NUMERIC(8, 2),
    sharpe_ratio NUMERIC(10, 4),
    metrics_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 17. backtest_trades
CREATE TABLE IF NOT EXISTS backtest_trades (
    id BIGSERIAL PRIMARY KEY,
    backtest_run_id UUID NOT NULL REFERENCES backtest_runs(id) ON DELETE CASCADE,
    symbol VARCHAR(40) NOT NULL,
    side VARCHAR(10) NOT NULL CHECK (side IN ('LONG', 'SHORT')),
    entry_time TIMESTAMPTZ NOT NULL,
    exit_time TIMESTAMPTZ NOT NULL,
    entry_price NUMERIC(14, 4) NOT NULL,
    exit_price NUMERIC(14, 4) NOT NULL,
    quantity INTEGER NOT NULL,
    gross_pnl NUMERIC(16, 2) NOT NULL,
    charges_inr NUMERIC(12, 2) NOT NULL,
    net_pnl NUMERIC(16, 2) NOT NULL,
    exit_reason VARCHAR(64) NOT NULL
);

-- 18. paper_portfolios
CREATE TABLE IF NOT EXISTS paper_portfolios (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    virtual_capital_inr NUMERIC(16, 2) NOT NULL DEFAULT 1000000.00,
    available_cash_inr NUMERIC(16, 2) NOT NULL DEFAULT 1000000.00,
    realized_pnl_inr NUMERIC(16, 2) NOT NULL DEFAULT 0.00,
    daily_loss_limit_inr NUMERIC(14, 2) NOT NULL DEFAULT 25000.00,
    max_risk_per_trade_pct NUMERIC(5, 2) NOT NULL DEFAULT 1.50,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 19. paper_trades
CREATE TABLE IF NOT EXISTS paper_trades (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    portfolio_id UUID NOT NULL REFERENCES paper_portfolios(id) ON DELETE CASCADE,
    symbol VARCHAR(40) NOT NULL,
    side VARCHAR(10) NOT NULL CHECK (side IN ('BUY', 'SELL')),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    entry_price NUMERIC(14, 4) NOT NULL,
    stop_loss NUMERIC(14, 4) NOT NULL,
    target_1 NUMERIC(14, 4) NOT NULL,
    target_2 NUMERIC(14, 4),
    target_3 NUMERIC(14, 4),
    exit_price NUMERIC(14, 4),
    status VARCHAR(20) NOT NULL DEFAULT 'OPEN' CHECK (status IN ('OPEN', 'CLOSED', 'STOPPED_OUT', 'TARGET_HIT')),
    realized_pnl_inr NUMERIC(16, 2),
    notes TEXT,
    opened_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    closed_at TIMESTAMPTZ
);

-- 20. user_alerts
CREATE TABLE IF NOT EXISTS user_alerts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    symbol VARCHAR(40) NOT NULL,
    alert_type VARCHAR(32) NOT NULL CHECK (alert_type IN ('SIGNAL', 'PRICE', 'VOLUME', 'BREAKOUT', 'STOP_LOSS', 'TARGET_HIT')),
    condition_json JSONB NOT NULL,
    channel VARCHAR(24) NOT NULL DEFAULT 'IN_APP' CHECK (channel IN ('IN_APP', 'BROWSER', 'BOTH')),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    last_triggered_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 21. notifications
CREATE TABLE IF NOT EXISTS notifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    alert_id UUID REFERENCES user_alerts(id) ON DELETE SET NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    severity VARCHAR(16) NOT NULL DEFAULT 'INFO' CHECK (severity IN ('INFO', 'WARNING', 'CRITICAL')),
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 22. audit_logs
CREATE TABLE IF NOT EXISTS audit_logs (
    id BIGSERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    action VARCHAR(100) NOT NULL,
    resource VARCHAR(120) NOT NULL,
    ip_address VARCHAR(64),
    user_agent TEXT,
    metadata_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 23. data_provider_status
CREATE TABLE IF NOT EXISTS data_provider_status (
    id SERIAL PRIMARY KEY,
    provider_name VARCHAR(80) NOT NULL UNIQUE,
    provider_type VARCHAR(40) NOT NULL,
    status VARCHAR(32) NOT NULL CHECK (status IN ('CONNECTED', 'DEGRADED', 'DISCONNECTED', 'UNCONFIGURED')),
    data_freshness VARCHAR(32) NOT NULL CHECK (data_freshness IN ('LIVE', 'DELAYED_DATA', 'HISTORICAL_DATA', 'DEMO_DATA', 'DATA_UNAVAILABLE')),
    last_heartbeat_at TIMESTAMPTZ,
    last_error TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Seed core NSE symbols (metadata only, NO fabricated prices)
INSERT INTO market_symbols (symbol, exchange, name, instrument_type, sector, is_nifty50) VALUES
    ('NIFTY 50', 'NSE', 'NIFTY 50 Index', 'INDEX', 'Broad Market', FALSE),
    ('NIFTY BANK', 'NSE', 'NIFTY Bank Index', 'INDEX', 'Banking', FALSE),
    ('NIFTY FIN SERVICE', 'NSE', 'NIFTY Financial Services', 'INDEX', 'Financial Services', FALSE),
    ('NIFTY MIDCAP 100', 'NSE', 'NIFTY Midcap 100', 'INDEX', 'Midcap', FALSE),
    ('INDIA VIX', 'NSE', 'India VIX Volatility Index', 'INDEX', 'Volatility', FALSE),
    ('RELIANCE', 'NSE', 'Reliance Industries Ltd', 'EQUITY', 'Energy', TRUE),
    ('TCS', 'NSE', 'Tata Consultancy Services Ltd', 'EQUITY', 'IT', TRUE),
    ('HDFCBANK', 'NSE', 'HDFC Bank Ltd', 'EQUITY', 'Banking', TRUE),
    ('ICICIBANK', 'NSE', 'ICICI Bank Ltd', 'EQUITY', 'Banking', TRUE),
    ('INFY', 'NSE', 'Infosys Ltd', 'EQUITY', 'IT', TRUE),
    ('SBIN', 'NSE', 'State Bank of India', 'EQUITY', 'Banking', TRUE),
    ('BHARTIARTL', 'NSE', 'Bharti Airtel Ltd', 'EQUITY', 'Telecom', TRUE),
    ('ITC', 'NSE', 'ITC Ltd', 'EQUITY', 'FMCG', TRUE),
    ('LT', 'NSE', 'Larsen & Toubro Ltd', 'EQUITY', 'Infrastructure', TRUE),
    ('TATAMOTORS', 'NSE', 'Tata Motors Ltd', 'EQUITY', 'Automobile', TRUE)
ON CONFLICT (symbol) DO NOTHING;
