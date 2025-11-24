# src/data_normalization/storage.py
"""
Handles the persistence of normalized market data.

In a real system, this might use a time-series database like InfluxDB,
a relational database like PostgreSQL (with TimescaleDB), or even just
simple file-based storage like SQLite or Parquet files.

For this scaffold, we will implement a simple in-memory storage solution
that mimics a database interface.
"""

import logging
from typing import Dict, List
from src.shared.data_models import NormalizedMarketSnapshot, Token

logger = logging.getLogger(__name__)

class InMemoryStorage:
    """
    A simple in-memory key-value store to act as a placeholder for a real database.
    It stores the latest snapshot for each token and a historical list.
    """

    def __init__(self):
        """Initializes the in-memory storage."""
        # Stores the most recent snapshot for a given token address
        self._latest_snapshots: Dict[str, NormalizedMarketSnapshot] = {}
        # Stores a list of all historical snapshots for a token address
        self._historical_snapshots: Dict[str, List[NormalizedMarketSnapshot]] = {}
        logger.info("InMemoryStorage initialized.")

    def save_snapshot(self, snapshot: NormalizedMarketSnapshot):
        """
        Saves a new market snapshot to the in-memory store.

        Args:
            snapshot (NormalizedMarketSnapshot): The snapshot to save.
        """
        token_address = snapshot.token.address
        self._latest_snapshots[token_address] = snapshot

        if token_address not in self._historical_snapshots:
            self._historical_snapshots[token_address] = []
        self._historical_snapshots[token_address].append(snapshot)

        logger.debug(f"Saved snapshot for token {token_address} at {snapshot.timestamp}")

    def get_latest_snapshot(self, token_address: str) -> NormalizedMarketSnapshot | None:
        """
        Retrieves the most recent market snapshot for a given token.

        Args:
            token_address (str): The address of the token.

        Returns:
            NormalizedMarketSnapshot | None: The latest snapshot, or None if not found.
        """
        return self._latest_snapshots.get(token_address)

    def get_historical_snapshots(self, token_address: str, limit: int = 100) -> List[NormalizedMarketSnapshot]:
        """
        Retrieves a list of historical snapshots for a given token.

        Args:
            token_address (str): The address of the token.
            limit (int): The maximum number of historical snapshots to return.

        Returns:
            List[NormalizedMarketSnapshot]: A list of snapshots, sorted from oldest to newest.
        """
        history = self._historical_snapshots.get(token_address, [])
        return history[-limit:]

    def get_all_known_tokens(self) -> List[Token]:
        """
        Returns a list of all tokens for which we have stored data.

        Returns:
            List[Token]: A list of Token objects.
        """
        return [snapshot.token for snapshot in self._latest_snapshots.values()]

# In a real application, you might have a factory function like this:
#
# def get_storage_engine(config: Dict):
#     """
#     Factory function to get the appropriate storage engine based on config.
#     """
#     engine_type = config.get("storage_type", "in_memory")
#     if engine_type == "sqlite":
#         # return SQLiteStorage(config.get("db_path"))
#         raise NotImplementedError("SQLite storage is not yet implemented.")
#     elif engine_type == "in_memory":
#         return InMemoryStorage()
#     else:
#         raise ValueError(f"Unknown storage engine type: {engine_type}")
