# src/strategy/models.py
"""
Contains data models specific to the Strategy and Decision Layer.
"""

from dataclasses import dataclass
from typing import Any, Dict
from src.shared.data_models import Token

@dataclass
class StrategyInput:
    """
    A container for all data required by the strategy engine to make a decision.
    This bundles the normalized snapshot and the analysis scores together.
    """
    snapshot: "NormalizedMarketSnapshot"
    scores: "AnalysisScores"
    ai_insights: Dict[str, Any] | None = None # Optional insights from the AI layer

@dataclass
class StrategyRecommendation:
    """
    The output of the strategy engine. It's a clear, actionable recommendation.
    This is a more refined version of the `TradingRecommendation` in shared models,
    used internally within the strategy layer before being finalized.
    """
    token: Token
    action: str  # "BUY", "SELL", or "HOLD"
    reasoning: str
    confidence: float
    strategy_name: str
