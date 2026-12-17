"""Market News Intelligence & FII/DII Service.

STRICT RULE: Never invent news headlines, URLs, sources, or FII/DII figures.
If no live RSS/news feed or official exchange FII/DII feed is connected,
return empty lists with explicit DATA_UNAVAILABLE status.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional
from app.providers.base import now_ist_iso
from app.schemas.schemas import DataStatus

NEWS_CATEGORIES = [
    "Indian market news",
    "RBI announcements",
    "SEBI announcements",
    "NSE/BSE announcements",
    "FII/DII data",
    "Corporate earnings",
    "Banking news",
    "Global market news",
    "US Federal Reserve",
    "Crude oil",
    "Geopolitical events",
]

BULLISH_KEYWORDS = ("rally", "surge", "beat", "upgrade", "rate cut", "inflow", "growth", "record high", "dividend")
BEARISH_KEYWORDS = ("fall", "plunge", "miss", "downgrade", "rate hike", "outflow", "inflation spike", "penalty", "war")

SECTOR_KEYWORDS = {
    "Banking": ("rbi", "bank", "npa", "credit", "repo"),
    "IT": ("infosys", "tcs", "wipro", "hcl", "us fed", "nasdaq"),
    "Energy": ("crude", "oil", "ongc", "reliance", "opec"),
    "Auto": ("auto", "ev", "tata motors", "maruti", "bajaj"),
    "Pharma": ("pharma", "usfda", "drug", "sun pharma"),
}


def classify_news_item(headline: str) -> Dict[str, Any]:
    low = headline.lower()
    b_hits = sum(1 for k in BULLISH_KEYWORDS if k in low)
    s_hits = sum(1 for k in BEARISH_KEYWORDS if k in low)
    sentiment = "NEUTRAL"
    if b_hits > s_hits:
        sentiment = "BULLISH"
    elif s_hits > b_hits:
        sentiment = "BEARISH"

    sectors = [sec for sec, kws in SECTOR_KEYWORDS.items() if any(kw in low for kw in kws)]
    return {
        "impact_sentiment": sentiment,
        "affected_sectors": sectors or ["Broad Market"],
    }


def generate_gujarati_summary_placeholder(headline: str, sentiment: str) -> str:
    """Deterministic Gujarati status line when no external LLM provider is configured."""
    sent_gu = {"BULLISH": "તેજીની શક્યતા", "BEARISH": "મંદીની શક્યતા", "NEUTRAL": "તટસ્થ અસર"}.get(sentiment, "તટસ્થ અસર")
    return f"બજાર અપડેટ ({sent_gu}): {headline}"


class NewsAndInstitutionalService:
    def __init__(self) -> None:
        self._news_items: List[Dict[str, Any]] = []
        self._fii_dii_records: List[Dict[str, Any]] = []

    def ingest_verified_news(self, items: List[Dict[str, Any]]) -> int:
        added = 0
        for item in items:
            if not item.get("headline") or not item.get("source") or not item.get("original_url"):
                continue
            analysis = classify_news_item(item["headline"])
            record = {
                "headline": item["headline"],
                "source": item["source"],
                "category": item.get("category", "Indian market news"),
                "published_at": item.get("published_at") or now_ist_iso(),
                "original_url": item["original_url"],
                "verified_status": item.get("verified_status", "UNVERIFIED"),
                "impact_sentiment": analysis["impact_sentiment"],
                "affected_sectors": analysis["affected_sectors"],
                "potential_market_impact": f"Keyword-classified {analysis['impact_sentiment']} relevance for {', '.join(analysis['affected_sectors'])}.",
                "gujarati_summary": item.get("gujarati_summary") or generate_gujarati_summary_placeholder(item["headline"], analysis["impact_sentiment"]),
            }
            self._news_items.append(record)
            added += 1
        return added

    def list_news(self, category: Optional[str] = None) -> Dict[str, Any]:
        items = self._news_items
        if category:
            items = [i for i in items if i["category"].lower() == category.lower()]
        return {
            "categories": NEWS_CATEGORIES,
            "items": items,
            "count": len(items),
            "source": "verified_news_ingestor" if items else "no_news_feed_configured",
            "data_status": DataStatus.LIVE.value if items else DataStatus.DATA_UNAVAILABLE.value,
            "timestamp": now_ist_iso(),
            "message": None if items else "DATA UNAVAILABLE: Connect an official NSE/BSE/RBI/SEBI RSS or licensed financial news API. News items are never invented.",
        }

    def get_fii_dii(self) -> Dict[str, Any]:
        return {
            "records": self._fii_dii_records,
            "segments": ["FII_CASH", "DII_CASH", "FII_INDEX_FUTURES", "FII_INDEX_OPTIONS"],
            "source": "nse_official_feed" if self._fii_dii_records else "no_fii_dii_feed_configured",
            "data_classification": "OFFICIAL_EXCHANGE" if self._fii_dii_records else "UNAVAILABLE",
            "data_status": DataStatus.LIVE.value if self._fii_dii_records else DataStatus.DATA_UNAVAILABLE.value,
            "timestamp": now_ist_iso(),
            "message": None if self._fii_dii_records else "DATA UNAVAILABLE: Official NSE FII/DII provisional/final reports are not connected. No estimates are fabricated.",
        }


news_service = NewsAndInstitutionalService()
