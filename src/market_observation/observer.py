# src/market_observation/observer.py
"""
The Market Observation Layer.

Connects to blockchain data sources and emits raw market events.
In simulation mode, it generates a stream of mock events from the config file.
"""

import time
from typing import Any, Dict, Generator
from datetime import datetime
import logging

from src.market_observation.events import (
    TokenCreationEvent,
    LiquidityEvent,
    PriceUpdateEvent,
    MarketHealthSignal,
    MarketEvent
)

logger = logging.getLogger(__name__)

class MarketObserver:
    """
    Observes the market for trading opportunities.

    In a real implementation, this class would manage WebSocket connections to RPC
    endpoints or subscribe to real-time data APIs. For this scaffold, it simulates
    this by yielding mock events defined in the configuration.
    """

    def __init__(self, config: Dict):
        """
        Initializes the MarketObserver.

        Args:
            config (Dict): The 'market_observation' section of the configuration.
        """
        self.config = config
        self.simulation_mode = config.get("simulation", {}).get("enabled", False)
        logger.info("MarketObserver initialized.")
        if self.simulation_mode:
            logger.info("Running in simulation mode.")

    def event_stream(self) -> Generator[MarketEvent, None, None]:
        """
        A generator that yields market events as they happen.

        This is the core method of this layer. Downstream layers will consume
        events from this stream.

        Yields:
            Generator[MarketEvent, None, None]: A stream of market events.
        """
        if self.simulation_mode:
            yield from self._simulation_stream()
        else:
            # TODO: Implement real-time event sourcing.
            # This would involve connecting to a WebSocket, polling an API, etc.
            # For now, we'll just log a message and yield nothing.
            logger.warning("Real-time event stream is not implemented. The system will do nothing.")
            return

    def _simulation_stream(self) -> Generator[MarketEvent, None, None]:
        """
        Generates a stream of mock events based on the 'mock_event_stream'
        list in the configuration file.
        """
        mock_events = self.config.get("simulation", {}).get("mock_event_stream", [])
        logger.info(f"Found {len(mock_events)} mock events to simulate.")

        for event_data in mock_events:
            event = self._create_event_from_data(event_data)
            if event:
                logger.debug(f"Simulating event: {event.event_type} for token {getattr(event, 'token_address', 'N/A')}")
                yield event
                time.sleep(1) # Simulate time passing between events

        logger.info("Finished simulating all mock events.")

    def _create_event_from_data(self, event_data: Dict[str, Any]) -> MarketEvent | None:
        """
        A factory function to create specific event objects from dictionary data.
        """
        event_type_str = event_data.pop("type", None)
        # Ensure timestamp is a datetime object
        if "timestamp" in event_data:
            event_data["timestamp"] = datetime.fromisoformat(event_data["timestamp"].replace("Z", "+00:00"))

        # Common fields for all events
        base_fields = {
            "source": "simulation",
            **event_data
        }

        if event_type_str == "TokenCreation":
            return TokenCreationEvent(event_type="TokenCreation", **base_fields)
        elif event_type_str == "Liquidity":
            return LiquidityEvent(event_type="Liquidity", **base_fields)
        elif event_type_str == "PriceUpdate":
            return PriceUpdateEvent(event_type="PriceUpdate", **base_fields)
        else:
            logger.warning(f"Unknown mock event type '{event_type_str}' in config. Skipping.")
            return None
