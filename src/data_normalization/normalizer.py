# src/data_normalization/normalizer.py
"""
The Data Normalization and Snapshot Layer.

This layer consumes raw events from the Market Observation Layer, transforms them
into standardized `NormalizedMarketSnapshot` objects, and persists them using a
storage engine. It also calculates derived metrics.
"""

import logging
from typing import Dict

from src.market_observation.events import MarketEvent, TokenCreationEvent, LiquidityEvent, PriceUpdateEvent
from src.shared.data_models import NormalizedMarketSnapshot, Token
from src.data_normalization.storage import InMemoryStorage

logger = logging.getLogger(__name__)

class DataNormalizer:
    """
    Transforms raw market events into consistent, structured snapshots.
    """

    def __init__(self, config: Dict, storage: InMemoryStorage):
        """
        Initializes the DataNormalizer.

        Args:
            config (Dict): The application's configuration.
            storage (InMemoryStorage): The storage engine for persisting snapshots.
        """
        self.config = config
        self.storage = storage
        logger.info("DataNormalizer initialized.")

    def process_event(self, event: MarketEvent) -> NormalizedMarketSnapshot | None:
        """
        The main entry point for this layer. It takes a raw market event,
        processes it, and returns an updated market snapshot.

        Args:
            event (MarketEvent): The raw event from the observer.

        Returns:
            NormalizedMarketSnapshot | None: The newly created or updated snapshot,
                                            or None if the event was not processed.
        """
        if not hasattr(event, 'token_address'):
            logger.debug(f"Skipping event of type {event.event_type} as it has no token address.")
            return None

        # Get the last known state of the token, or create a new one
        latest_snapshot = self.storage.get_latest_snapshot(event.token_address)
        
        if latest_snapshot:
            # Update the existing snapshot
            updated_snapshot = self._update_snapshot(latest_snapshot, event)
        else:
            # Create a new snapshot from scratch (likely from a TokenCreationEvent)
            updated_snapshot = self._create_new_snapshot(event)

        if updated_snapshot:
            # Calculate derived metrics (like moving averages, RSI, etc.)
            updated_snapshot = self._calculate_derived_metrics(updated_snapshot)
            
            # Save the final snapshot
            self.storage.save_snapshot(updated_snapshot)
            logger.debug(f"Processed event and updated snapshot for token {updated_snapshot.token.symbol}")
            return updated_snapshot
        
        return None

    def _update_snapshot(self, snapshot: NormalizedMarketSnapshot, event: MarketEvent) -> NormalizedMarketSnapshot:
        """Updates an existing snapshot with data from a new event."""
        snapshot.timestamp = event.timestamp
        if isinstance(event, LiquidityEvent):
            snapshot.liquidity_usd = event.liquidity_usd
        elif isinstance(event, PriceUpdateEvent):
            snapshot.price_usd = event.price_usd
            snapshot.volume_24h_usd = event.volume_24h_usd
        
        # The market cap can be recalculated on any price update
        # Note: This is a naive calculation. A real one needs circulating supply.
        if snapshot.price_usd and snapshot.holder_count: # holder_count is a proxy for supply here
             snapshot.market_cap_usd = snapshot.price_usd * 1000000 # Placeholder calculation
        
        return snapshot

    def _create_new_snapshot(self, event: MarketEvent) -> NormalizedMarketSnapshot | None:
        """Creates a new snapshot, typically from a TokenCreationEvent."""
        if isinstance(event, TokenCreationEvent):
            token = Token(
                address=event.token_address,
                name=event.name,
                symbol=event.symbol
            )
            return NormalizedMarketSnapshot(
                token=token,
                timestamp=event.timestamp,
                price_usd=0.0,
                liquidity_usd=0.0,
                volume_24h_usd=0.0,
                holder_count=1, # Starts with at least one holder (the creator)
                market_cap_usd=0.0
            )
        logger.warning(f"Cannot create new snapshot from event type {event.event_type}. A TokenCreationEvent is expected first.")
        return None

    def _calculate_derived_metrics(self, snapshot: NormalizedMarketSnapshot) -> NormalizedMarketSnapshot:
        """
        Calculates technical indicators and other derived metrics.

        In a real implementation, this would use the historical data from storage
        to compute things like RSI, moving averages, etc.
        """
        # TODO: Implement real metric calculations.
        # For now, we'll add some placeholder values.
        history = self.storage.get_historical_snapshots(snapshot.token.address)
        if len(history) > 5:
            # Example: Calculate a simple 5-period moving average
            last_5_prices = [s.price_usd for s in history[-5:]]
            sma_5 = sum(last_5_prices) / len(last_5_prices)
            snapshot.derived_metrics['sma_5'] = sma_5

        snapshot.derived_metrics['rsi_14'] = 50.0 # Neutral RSI
        snapshot.derived_metrics['vwap'] = snapshot.price_usd * 1.01 # Placeholder VWAP
        
        logger.debug(f"Calculated derived metrics for {snapshot.token.symbol}: {snapshot.derived_metrics}")
        return snapshot
