# src/analysis/scorer.py
"""
The Analysis and Scoring Layer.

This layer consumes a `NormalizedMarketSnapshot` and produces a set of objective
scores that quantify the opportunity's risk, momentum, and trustworthiness.
"""

import logging
from typing import Dict

from src.shared.data_models import NormalizedMarketSnapshot, AnalysisScores

logger = logging.getLogger(__name__)

class AnalysisScorer:
    """
    Evaluates a market snapshot and assigns scores based on configurable rules.
    """

    def __init__(self, config: Dict):
        """
        Initializes the AnalysisScorer.

        Args:
            config (Dict): The 'analysis' section of the configuration.
        """
        self.config = config
        self.weights = self.config.get("scoring_weights", {})
        self.thresholds = self.config.get("thresholds", {})
        logger.info("AnalysisScorer initialized.")

    def score_snapshot(self, snapshot: NormalizedMarketSnapshot) -> AnalysisScores:
        """
        Analyzes a snapshot and computes all relevant scores.

        Args:
            snapshot (NormalizedMarketSnapshot): The data to analyze.

        Returns:
            AnalysisScores: An object containing the computed scores.
        """
        risk_score = self._compute_risk_score(snapshot)
        momentum_score = self._compute_momentum_score(snapshot)
        trust_score = self._compute_trust_score(snapshot)

        # Combine scores into a single composite rating using configured weights
        composite_rating = (
            risk_score * self.weights.get("risk_score", 0.34) +
            momentum_score * self.weights.get("momentum_score", 0.33) +
            trust_score * self.weights.get("trust_score", 0.33)
        )

        scores = AnalysisScores(
            risk_score=risk_score,
            momentum_score=momentum_score,
            trust_score=trust_score,
            composite_rating=composite_rating
        )
        
        logger.debug(f"Scored snapshot for {snapshot.token.symbol}: "
                     f"Risk={risk_score:.2f}, Momentum={momentum_score:.2f}, Trust={trust_score:.2f}")
        
        return scores

    def _compute_risk_score(self, snapshot: NormalizedMarketSnapshot) -> float:
        """
        Computes a risk score from 0.0 (low risk) to 1.0 (high risk).

        Factors considered:
        - Low liquidity = high risk
        - High volatility = high risk
        """
        # TODO: Implement a more sophisticated risk calculation.
        
        # Score based on liquidity
        min_liquidity = self.thresholds.get("min_liquidity_usd", 10000)
        liquidity_score = 1.0 - min(1.0, snapshot.liquidity_usd / min_liquidity)

        # Placeholder for volatility score
        volatility_score = 0.5 # Assume medium volatility

        # Combine scores (simple average for now)
        risk_score = (liquidity_score + volatility_score) / 2.0
        return round(risk_score, 2)

    def _compute_momentum_score(self, snapshot: NormalizedMarketSnapshot) -> float:
        """
        Computes a momentum score from 0.0 (bearish) to 1.0 (bullish).

        Factors considered:
        - Price change (e.g., using moving averages)
        - Trading volume
        """
        # TODO: Implement a real momentum calculation.
        
        # Example using a placeholder moving average from derived metrics
        sma_5 = snapshot.derived_metrics.get('sma_5')
        if sma_5 and sma_5 > 0:
            # If price is above the moving average, it's bullish
            price_momentum = 1.0 if snapshot.price_usd > sma_5 else 0.0
        else:
            price_momentum = 0.5 # Neutral if no data

        # Example using volume
        volume_momentum = min(1.0, snapshot.volume_24h_usd / 1000000) # Cap at $1M volume

        momentum_score = (price_momentum + volume_momentum) / 2.0
        return round(momentum_score, 2)

    def _compute_trust_score(self, snapshot: NormalizedMarketSnapshot) -> float:
        """
        Computes a trust score from 0.0 (scam/unreliable) to 1.0 (trustworthy).

        Factors considered:
        - Honeypot patterns (not implemented)
        - Holder concentration (not implemented)
        - Contract metadata quality (not implemented)
        """
        # TODO: Implement real trust/scam detection logic.
        # This is a critical component for trading new tokens.
        
        # For the scaffold, we'll return a neutral default score.
        trust_score = 0.7
        return round(trust_score, 2)
