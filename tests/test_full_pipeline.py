# tests/test_full_pipeline.py
import unittest
import yaml
import os

# Import all the necessary components from the src modules
from src.market_observation.observer import MarketObserver
from src.data_normalization.storage import InMemoryStorage
from src.data_normalization.normalizer import DataNormalizer
from src.analysis.scorer import AnalysisScorer
from src.strategy.engine import StrategyEngine
from src.strategy.models import StrategyInput
from src.shared.data_models import SystemState
from src.safety.enforcer import SafetyEnforcer
from src.execution.simulator import TradeSimulator

class TestFullPipeline(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Set up the full pipeline with a mock configuration."""
        # Use the actual default config file to make this a true integration test
        config_path = "config/default.yaml"
        if not os.path.exists(config_path):
            raise FileNotFoundError("Cannot run pipeline test without config/default.yaml")
        
        with open(config_path, 'r') as f:
            cls.config = yaml.safe_load(f)

        # Ensure the mock event stream is predictable for the test
        cls.config['market_observation']['simulation']['mock_event_stream'] = [
            {
                "type": "TokenCreation",
                "token_address": "TEST_TOKEN_ADDR",
                "name": "Test Token",
                "symbol": "TEST",
                "timestamp": "2025-01-01T12:00:00Z"
            },
            {
                        "type": "Liquidity",
                        "token_address": "TEST_TOKEN_ADDR",
                        "liquidity_usd": 80000.0,
                        "change_amount_usd": 20000.0,
                        "timestamp": "2025-01-01T12:01:00Z"            },
            {
                "type": "PriceUpdate",
                "token_address": "TEST_TOKEN_ADDR",
                "price_usd": 0.02,
                "volume_24h_usd": 1500000.0,
                "timestamp": "2025-01-01T12:05:00Z"
            }
        ]
        # Tweak strategy to be predictable
        cls.config['strategy']['profiles']['default_momentum'][0]['condition'] = "analysis.momentum_score > 0.5"


    def test_end_to_end_flow(self):
        """
        Tests the entire data processing pipeline from event observation to
        generating a transaction preview.
        """
        # 1. Initialize Layers
        system_state = SystemState()
        storage = InMemoryStorage()
        observer = MarketObserver(self.config['market_observation'])
        normalizer = DataNormalizer(self.config, storage)
        scorer = AnalysisScorer(self.config['analysis'])
        strategy_engine = StrategyEngine(self.config['strategy'])
        safety_enforcer = SafetyEnforcer(self.config['safety'])
        simulator = TradeSimulator(self.config)

        # 2. Process the event stream
        final_preview = None
        for event in observer.event_stream():
            snapshot = normalizer.process_event(event)
            if not snapshot:
                continue

            scores = scorer.score_snapshot(snapshot)
            strategy_input = StrategyInput(snapshot=snapshot, scores=scores)
            recommendation = strategy_engine.evaluate(strategy_input)

            if recommendation.action == "HOLD":
                continue
            
            # Convert to the final recommendation object for the next layers
            from src.shared.data_models import TradingRecommendation
            final_recommendation = TradingRecommendation(
                token=recommendation.token,
                action=recommendation.action,
                reasoning=recommendation.reasoning,
                confidence=recommendation.confidence,
                source_strategy=recommendation.strategy_name,
                supporting_data={'price_usd': snapshot.price_usd}
            )

            safety_summary = safety_enforcer.validate(final_recommendation, system_state)
            if not safety_summary.passed_all_checks:
                continue

            final_preview = simulator.create_transaction_preview(final_recommendation, safety_summary, system_state)

        # 3. Assertions
        # Based on the mock data (high liquidity, high volume, price > sma),
        # we expect a BUY recommendation.
        self.assertIsNotNone(final_preview, "The pipeline should have produced a final transaction preview.")
        self.assertEqual(final_preview.action, "BUY", "The final recommendation should be to BUY.")
        self.assertEqual(final_preview.token.symbol, "TEST", "The action should be for the correct token.")
        self.assertTrue(final_preview.safety_summary.passed_all_checks, "All safety checks should have passed.")
        self.assertGreater(final_preview.amount_in, 0, "The transaction should have a non-zero input amount.")
        self.assertGreater(final_preview.amount_out_est, 0, "The transaction should have a non-zero output amount.")

if __name__ == '__main__':
    unittest.main()
