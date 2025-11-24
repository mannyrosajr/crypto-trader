# src/market_observation/events.py
"""
Defines the specific event types that the Market Observation Layer can emit.
These are raw, unprocessed events directly from the data source.
"""

from dataclasses import dataclass
from datetime import datetime
from src.shared.data_models import MarketEvent

@dataclass
class TokenCreationEvent(MarketEvent):
    """Emitted when a new token contract is detected."""
    token_address: str
    name: str
    symbol: str

@dataclass
class LiquidityEvent(MarketEvent):
    """Emitted when liquidity is added or removed from a pool."""
    token_address: str
    liquidity_usd: float
    change_amount_usd: float

@dataclass
class PriceUpdateEvent(MarketEvent):
    """Emitted on a significant price change or regular interval."""
    token_address: str
    price_usd: float
    volume_24h_usd: float

@dataclass
class MarketHealthSignal(MarketEvent):
    """
    Emitted to provide a broader market context (e.g., high gas fees,
    widespread panic, or bullish sentiment).
    """
    signal_type: str # e.g., "HighGasFees", "MarketSentimentBullish"
    value: float # A score or metric for the signal
    description: str

# Example of how you might create an event
def example():
    now = datetime.utcnow()
    return TokenCreationEvent(
        timestamp=now,
        source="mock_source",
        token_address="12345_mock_address_67890",
        name="Mock Token",
        symbol="MOCK"
    )
