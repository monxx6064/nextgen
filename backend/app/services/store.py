"""Thread-safe in-memory state store (used alongside PostgreSQL in dev/tests)."""
from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from app.core.security import hash_password, verify_password
from app.providers.base import now_ist_iso


class AppStateStore:
    def __init__(self) -> None:
        self.users_by_email: Dict[str, Dict[str, Any]] = {}
        self.users_by_id: Dict[str, Dict[str, Any]] = {}
        self.strategies: Dict[str, List[Dict[str, Any]]] = {}
        self.portfolios: Dict[str, Dict[str, Any]] = {}
        self.paper_trades: Dict[str, List[Dict[str, Any]]] = {}
        self.alerts: Dict[str, List[Dict[str, Any]]] = {}
        self.signal_history: List[Dict[str, Any]] = []

    def register_user(self, email: str, full_name: str, password: str, role: str = "analyst") -> Dict[str, Any]:
        key = email.strip().lower()
        if key in self.users_by_email:
            raise ValueError("Email already registered")
        uid = str(uuid.uuid4())
        user = {
            "id": uid,
            "email": key,
            "full_name": full_name.strip(),
            "password_hash": hash_password(password),
            "role": role,
            "language": "en",
            "theme": "dark",
            "created_at": now_ist_iso(),
        }
        self.users_by_email[key] = user
        self.users_by_id[uid] = user
        self.portfolios[uid] = {
            "user_id": uid,
            "mode": "PAPER_TRADING_ONLY",
            "order_execution_enabled": False,
            "virtual_capital_inr": 1_000_000.0,
            "available_cash_inr": 1_000_000.0,
            "realized_pnl_inr": 0.0,
            "unrealized_pnl_inr": 0.0,
            "daily_loss_limit_inr": 25_000.0,
            "max_risk_per_trade_pct": 1.5,
            "updated_at": now_ist_iso(),
        }
        self.paper_trades[uid] = []
        self.strategies[uid] = []
        self.alerts[uid] = []
        return user

    def authenticate(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        user = self.users_by_email.get(email.strip().lower())
        if not user or not verify_password(password, user["password_hash"]):
            return None
        return user

    def get_portfolio(self, user_id: str) -> Dict[str, Any]:
        if user_id not in self.portfolios:
            self.portfolios[user_id] = {
                "user_id": user_id,
                "mode": "PAPER_TRADING_ONLY",
                "order_execution_enabled": False,
                "virtual_capital_inr": 1_000_000.0,
                "available_cash_inr": 1_000_000.0,
                "realized_pnl_inr": 0.0,
                "unrealized_pnl_inr": 0.0,
                "daily_loss_limit_inr": 25_000.0,
                "max_risk_per_trade_pct": 1.5,
                "updated_at": now_ist_iso(),
            }
            self.paper_trades[user_id] = []
        trades = self.paper_trades.get(user_id, [])
        open_trades = [t for t in trades if t["status"] == "OPEN"]
        risk_exposure = sum(abs(t["entry_price"] - t["stop_loss"]) * t["quantity"] for t in open_trades)
        return {
            **self.portfolios[user_id],
            "open_risk_exposure_inr": round(risk_exposure, 2),
            "open_trades_count": len(open_trades),
            "trades": trades,
        }

    def add_paper_trade(self, user_id: str, trade_data: Dict[str, Any]) -> Dict[str, Any]:
        portfolio = self.get_portfolio(user_id)
        notional = trade_data["entry_price"] * trade_data["quantity"]
        if notional > portfolio["available_cash_inr"]:
            raise ValueError("Insufficient virtual cash in paper portfolio")
        trade = {
            "id": str(uuid.uuid4()),
            **trade_data,
            "symbol": trade_data["symbol"].upper(),
            "status": "OPEN",
            "realized_pnl_inr": None,
            "opened_at": now_ist_iso(),
            "closed_at": None,
            "execution_type": "SIMULATED_PAPER_ONLY",
        }
        self.portfolios[user_id]["available_cash_inr"] = round(portfolio["available_cash_inr"] - notional, 2)
        self.portfolios[user_id]["updated_at"] = now_ist_iso()
        self.paper_trades[user_id].append(trade)
        return trade


store = AppStateStore()
