# tests/test_scorer.py
import unittest
from datetime import datetime

from src.analysis.scorer import AnalysisScorer
from src.shared.data_models import NormalizedMarketSnapshot, Token

class TestAnalysisScorer(unittest.TestCase):

    def setUp(self):
        """Set up a mock config and a scorer instance."""
        self.mock_config = {
            "scoring_weights": {
                "risk_score": 0.5,
                "momentum_score": 0.3,
                "trust_score": 0.2
            },
            "thresholds": {
                "min_liquidity_usd": 50000,
                "max_volatility_24h_percent": 100
            }
        }
        self.scorer = AnalysisScorer(self.mock_config)
        self.mock_token = Token(address="mock_token_addr", name="Mock Token", symbol="MOCK")

    def test_low_risk_snapshot(self):
        """Test that a snapshot with good metrics gets a low risk score."""
        snapshot = NormalizedMarketSnapshot(
            token=self.mock_token,
            timestamp=datetime.utcnow(),
            price_usd=1.0,
            liquidity_usd=100000, # High liquidity
            volume_24h_usd=500000,
            holder_count=1000,
            market_cap_usd=1000000
        )
        scores = self.scorer.score_snapshot(snapshot)
        self.assertLess(scores.risk_score, 0.5, "A high-liquidity token should have a low risk score.")

    def test_high_risk_snapshot(self):
        """Test that a snapshot with poor metrics gets a high risk score."""
        snapshot = NormalizedMarketSnapshot(
            token=self.mock_token,
            timestamp=datetime.utcnow(),
            price_usd=0.01,
            liquidity_usd=1000, # Very low liquidity
            volume_24h_usd=5000,
            holder_count=50,
            market_cap_usd=50000
        )
        scores = self.scorer.score_snapshot(snapshot)
        self.assertGreater(scores.risk_score, 0.7, "A low-liquidity token should have a high risk score.")

    def test_bullish_momentum(self):
        """Test that a snapshot with bullish indicators gets a high momentum score."""
        snapshot = NormalizedMarketSnapshot(
            token=self.mock_token,
            timestamp=datetime.utcnow(),
            price_usd=1.5,
            liquidity_usd=100000,
            volume_24h_usd=2000000, # High volume
            holder_count=1000,
            market_cap_usd=1500000,
            derived_metrics={'sma_5': 1.2} # Price is above SMA
        )
        scores = self.scorer.score_snapshot(snapshot)
        self.assertGreater(scores.momentum_score, 0.7, "A token with price above SMA and high volume should have high momentum.")

    def test_composite_score_calculation(self):
        """Test that the composite score is calculated correctly based on weights."""
        # We can monkey-patch the individual score methods to return fixed values
        self.scorer._compute_risk_score = lambda x: 0.2
        self.scorer._compute_momentum_score = lambda x: 0.8
        self.scorer._compute_trust_score = lambda x: 0.9

        snapshot = NormalizedMarketSnapshot(
            token=self.mock_token,
            timestamp=datetime.utcnow(),
            price_usd=1.0,
            liquidity_usd=100000,
            volume_24h_usd=500000,
            holder_count=1000,
            market_cap_usd=1000000
        )
        
        scores = self.scorer.score_snapshot(snapshot)
        
        expected_composite = (0.2 * 0.5) + (0.8 * 0.3) + (0.9 * 0.2)
        self.assertAlmostEqual(scores.composite_rating, expected_composite)

if __name__ == '__main__':
    unittest.main()
