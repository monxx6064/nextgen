"""Initial NextGen Market AI schema (23 tables).

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-17
"""
from pathlib import Path
from alembic import op

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    schema_file = Path(__file__).resolve().parents[2] / "schema.sql"
    op.execute(schema_file.read_text(encoding="utf-8"))


def downgrade() -> None:
    tables = [
        "data_provider_status", "audit_logs", "notifications", "user_alerts",
        "paper_trades", "paper_portfolios", "backtest_trades", "backtest_runs",
        "strategy_conditions", "strategies", "institutional_activity", "market_news",
        "signal_history", "ai_signals", "technical_indicators", "market_snapshots",
        "market_candles", "market_ticks", "watchlist_symbols", "market_symbols",
        "watchlists", "user_settings", "users",
    ]
    for table in tables:
        op.execute(f"DROP TABLE IF EXISTS {table} CASCADE;")
