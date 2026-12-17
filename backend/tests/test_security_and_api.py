import unittest
from fastapi.testclient import TestClient

from app.main import app


class TestSecurityAndAPI(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_health_and_no_order_execution_endpoints(self) -> None:
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(data["trading_mode"], "SIGNALS_ONLY")
        self.assertFalse(data["order_execution_enabled"])

        # Security invariant: verify ZERO order-placement routes exist anywhere on the app
        route_paths = [getattr(route, "path", "") for route in app.routes]
        for path in route_paths:
            self.assertNotIn("/orders", path.lower())
            self.assertNotIn("/execute", path.lower())

    def test_auth_required_and_full_api_workflow(self) -> None:
        # Unauthenticated request must return 401
        unauth = self.client.get("/api/v1/market/overview")
        self.assertEqual(unauth.status_code, 401)

        # Register & Login
        reg = self.client.post(
            "/api/v1/auth/register",
            json={"email": "trader@nextgen.in", "full_name": "Aarav Patel", "password": "StrongPassword!2026"},
        )
        self.assertIn(reg.status_code, (201, 409))

        login = self.client.post(
            "/api/v1/auth/login",
            json={"email": "trader@nextgen.in", "password": "StrongPassword!2026"},
        )
        self.assertEqual(login.status_code, 200)
        tokens = login.json()
        headers = {"Authorization": f"Bearer {tokens['access_token']}"}

        # Refresh token flow
        ref = self.client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
        self.assertEqual(ref.status_code, 200)

        # Market overview must report DATA_UNAVAILABLE (never fabricated live prices)
        ov = self.client.get("/api/v1/market/overview", headers=headers)
        self.assertEqual(ov.status_code, 200)
        self.assertEqual(ov.json()["provider"]["data_freshness"], "DATA_UNAVAILABLE")

        # Options chain must report DATA_UNAVAILABLE
        oc = self.client.get("/api/v1/options/chain/NIFTY", headers=headers)
        self.assertEqual(oc.status_code, 200)
        self.assertEqual(oc.json()["data_status"], "DATA_UNAVAILABLE")

        # News & FII/DII must report DATA_UNAVAILABLE (never invented)
        self.assertEqual(self.client.get("/api/v1/news", headers=headers).json()["data_status"], "DATA_UNAVAILABLE")
        self.assertEqual(self.client.get("/api/v1/institutional/fii-dii", headers=headers).json()["data_status"], "DATA_UNAVAILABLE")

        # Strategy creation
        strat = self.client.post(
            "/api/v1/strategies",
            headers=headers,
            json={"name": "NIFTY EMA Cross", "strategy_type": "EMA_CROSSOVER", "symbols": ["NIFTY 50"], "timeframe": "15m"},
        )
        self.assertEqual(strat.status_code, 201)

        # Paper portfolio trade (simulated only)
        pt = self.client.post(
            "/api/v1/portfolio/paper-trade",
            headers=headers,
            json={"symbol": "RELIANCE", "side": "BUY", "quantity": 10, "entry_price": 2500.0, "stop_loss": 2450.0, "target_1": 2600.0},
        )
        self.assertEqual(pt.status_code, 201)
        self.assertEqual(pt.json()["execution_type"], "SIMULATED_PAPER_ONLY")

        # Alerts
        al = self.client.post(
            "/api/v1/alerts",
            headers=headers,
            json={"symbol": "NIFTY 50", "alert_type": "VOLUME", "condition": {"relative_volume_gte": 2.0}},
        )
        self.assertEqual(al.status_code, 201)


if __name__ == "__main__":
    unittest.main()
