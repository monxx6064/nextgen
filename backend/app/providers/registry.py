from __future__ import annotations

from app.core.config import settings
from app.providers.base import MarketDataProvider, UnconfiguredProvider
from app.providers.historical_adapter import HistoricalCSVAdapter
from app.providers.licensed_api_adapter import LicensedThirdPartyAdapter
from app.providers.nse_adapter import NSEDataProviderAdapter
from app.providers.optional_broker_adapter import OptionalBrokerMarketDataAdapter


def create_active_provider() -> MarketDataProvider:
    mode = settings.market_data_provider.lower().strip()
    if mode == "licensed_api":
        return LicensedThirdPartyAdapter()
    if mode == "nse_delayed":
        return NSEDataProviderAdapter()
    if mode == "historical_csv":
        return HistoricalCSVAdapter(settings.historical_data_dir)
    if mode == "optional_broker":
        return OptionalBrokerMarketDataAdapter()
    return UnconfiguredProvider()


active_provider: MarketDataProvider = create_active_provider()
