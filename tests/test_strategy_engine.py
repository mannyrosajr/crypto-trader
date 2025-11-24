# tests/test_strategy_engine.py
import unittest
from datetime import datetime

from src.strategy.engine import StrategyEngine
from src.strategy.models import StrategyInput
from src.shared.data_models import NormalizedMarketSnapshot, AnalysisScores, Token

class TestStrategyEngine(unittest.TestCase):

    def setUp(self):
        """Set up a mock config and a strategy engine instance."""
        self.mock_config = {
            "active_profile": "test_profile",
            "profiles": {
                "test_profile": [
                    {
                        "condition": "analysis.momentum_score > 0.8 and analysis.risk_score < 0.3",
                        "action": "BUY"
                    },
                    {
                        "condition": "analysis.risk_score >= 0.8",
                        "action": "SELL"
                    },
                    {
                        "condition": "default",
                        "action": "HOLD"
                    }
                ]
            }
        }
        self.engine = StrategyEngine(self.mock_config)
        self.mock_token = Token(address="mock_token_addr", name="Mock Token", symbol="MOCK")
        self.mock_snapshot = NormalizedMarketSnapshot(
            token=self.mock_token,
            timestamp=datetime.utcnow(),
            price_usd=1.0,
            liquidity_usd=100000,
            volume_24h_usd=500000,
            holder_count=1000,
            market_cap_usd=1000000
        )

    def test_buy_condition_met(self):
        """Test that a BUY recommendation is made when buy conditions are met."""
        scores = AnalysisScores(
            risk_score=0.2,          # Low risk
            momentum_score=0.9,      # High momentum
            trust_score=0.7,
            composite_rating=0.0
        )
        strategy_input = StrategyInput(snapshot=self.mock_snapshot, scores=scores)
        
        recommendation = self.engine.evaluate(strategy_input)
        
        self.assertEqual(recommendation.action, "BUY")
        self.assertIn("momentum_score > 0.8", recommendation.reasoning)

    def test_sell_condition_met(self):
        """Test that a SELL recommendation is made when sell conditions are met."""
        scores = AnalysisScores(
            risk_score=0.9,          # High risk
            momentum_score=0.5,
            trust_score=0.4,
            composite_rating=0.0
        )
        strategy_input = StrategyInput(snapshot=self.mock_snapshot, scores=scores)
        
        recommendation = self.engine.evaluate(strategy_input)
        
        self.assertEqual(recommendation.action, "SELL")
        self.assertIn("risk_score >= 0.8", recommendation.reasoning)

    def test_default_hold_condition(self):
        """Test that a HOLD recommendation is made when no other conditions are met."""
        scores = AnalysisScores(
            risk_score=0.5,          # Medium risk
            momentum_score=0.6,      # Medium momentum
            trust_score=0.7,
            composite_rating=0.0
        )
        strategy_input = StrategyInput(snapshot=self.mock_snapshot, scores=scores)
        
        recommendation = self.engine.evaluate(strategy_input)
        
        self.assertEqual(recommendation.action, "HOLD")
        self.assertIn("Default rule", recommendation.reasoning)

    def test_invalid_condition_string(self):
        """Test that the engine handles a malformed condition gracefully."""
        self.engine.active_rules = [{"condition": "this is not valid python", "action": "BUY"}]
        
        scores = AnalysisScores(risk_score=0.1, momentum_score=0.9, trust_score=0.9, composite_rating=0.0)
        strategy_input = StrategyInput(snapshot=self.mock_snapshot, scores=scores)
        
        # We expect it to fail evaluation and do nothing (or fall back to a default if one existed)
        # In this case, since there's no default, it should return a HOLD.
        recommendation = self.engine.evaluate(strategy_input)
        self.assertEqual(recommendation.action, "HOLD")


if __name__ == '__main__':
    unittest.main()
