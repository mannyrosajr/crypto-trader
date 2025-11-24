 # main.py
"""
The main entry point for the Ultimate Autonomous Crypto Trading System.

This script initializes all the layers of the system, loads the configuration,
and runs the main processing loop. In its current form, it operates in a
simulation mode based on the events defined in the config file.
"""

import yaml
import logging
import os
from typing import Dict

# Import all the necessary components from the src modules
from src.logging.logger import setup_logging, get_logger
from src.market_observation.observer import MarketObserver
from src.data_normalization.storage import InMemoryStorage
from src.data_normalization.normalizer import DataNormalizer
from src.analysis.scorer import AnalysisScorer
from src.optional_ai_reasoning.ai_interface import AIInterface
from src.strategy.engine import StrategyEngine
from src.strategy.models import StrategyInput
from src.shared.data_models import SystemState, TradingRecommendation
from src.safety.enforcer import SafetyEnforcer
from src.execution.simulator import TradeSimulator

def load_config(default_path: str = "config/default.yaml", local_path: str = "config/local.yaml") -> Dict:
    """
    Loads YAML config, layering a local config over a default one for security.
    """
    if not os.path.exists(default_path):
        raise FileNotFoundError(f"Default configuration file not found at {default_path}")

    with open(default_path, 'r') as f:
        config = yaml.safe_load(f)

    if os.path.exists(local_path):
        print(f"INFO: Loading local configuration from {local_path}")
        with open(local_path, 'r') as f:
            local_config = yaml.safe_load(f)
        
        # Merge local config into the default config
        for key, value in local_config.items():
            if isinstance(value, dict) and isinstance(config.get(key), dict):
                config[key].update(value)
            else:
                config[key] = value
    
    return config

def main():
    """
    The main execution function.
    """
    # 1. Load Configuration and Set Up Logging
    # -------------------------------------------------------------------------
    try:
        config = load_config()
    except FileNotFoundError as e:
        print(f"Error: {e}. Please ensure a 'config/default.yaml' file exists.")
        return

    # Create logs directory if it doesn't exist
    log_dir = os.path.dirname(config['logging']['log_file'])
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    setup_logging(config['logging'])
    logger = get_logger(__name__)
    logger.info("--- System Starting Up ---")

    # 2. Initialize All System Layers
    # -------------------------------------------------------------------------
    logger.info("Initializing system layers...")
    
    # Core state and storage
    system_state = SystemState()
    storage = InMemoryStorage()

    # Initialize each layer with its relevant config section
    observer = MarketObserver(config['market_observation'])
    normalizer = DataNormalizer(config, storage)
    scorer = AnalysisScorer(config['analysis'])
    ai_interface = AIInterface(config['ai_reasoning'])
    strategy_engine = StrategyEngine(config['strategy'])
    safety_enforcer = SafetyEnforcer(config['safety'])
    simulator = TradeSimulator(config)

    logger.info("All layers initialized successfully.")

    # 3. Main Processing Loop
    # -------------------------------------------------------------------------
    logger.info("Starting main processing loop...")
    
    # The event_stream is a generator that yields mock or real events
    for event in observer.event_stream():
        logger.info(f"--- New Event Received: {event.event_type} ---")

        # Layer 2: Normalization
        snapshot = normalizer.process_event(event)
        if not snapshot:
            logger.debug("Event did not result in an updated snapshot. Awaiting next event.")
            continue
        
        logger.info(f"Normalized Snapshot for {snapshot.token.symbol}: Price=${snapshot.price_usd:,.4f}, Liq=${snapshot.liquidity_usd:,.0f}")

        # Layer 3: Analysis & Scoring
        scores = scorer.score_snapshot(snapshot)
        logger.info(f"Analysis Scores: Risk={scores.risk_score:.2f}, Momentum={scores.momentum_score:.2f}, Trust={scores.trust_score:.2f}")

        # Layer 4 (Optional): AI Reasoning
        ai_insights = ai_interface.generate_insights(snapshot)
        if ai_insights:
            logger.info(f"AI Insights: {ai_insights}")

        # Layer 5: Strategy & Decision
        strategy_input = StrategyInput(snapshot=snapshot, scores=scores, ai_insights=ai_insights)
        strat_recommendation = strategy_engine.evaluate(strategy_input)
        logger.info(f"Strategy Recommendation: {strat_recommendation.action} {strat_recommendation.token.symbol} ({strat_recommendation.reasoning})")

        # If the recommendation is to HOLD, we can stop here for this event
        if strat_recommendation.action == "HOLD":
            logger.info("--- Event Processing Complete (HOLD) ---")
            continue

        # Prepare the final recommendation object
        final_recommendation = TradingRecommendation(
            token=strat_recommendation.token,
            action=strat_recommendation.action,
            reasoning=strat_recommendation.reasoning,
            confidence=strat_recommendation.confidence,
            source_strategy=strat_recommendation.strategy_name,
            supporting_data={'price_usd': snapshot.price_usd} # Add data needed by later stages
        )

        # Layer 6: Safety, Compliance & Constraints
        safety_summary = safety_enforcer.validate(final_recommendation, system_state)
        if not safety_summary.passed_all_checks:
            logger.warning(f"Recommendation to {final_recommendation.action} {final_recommendation.token.symbol} REJECTED by safety layer.")
            logger.info("--- Event Processing Complete (REJECTED) ---")
            continue
        
        logger.info("Recommendation passed all safety checks.")

        # Layer 7: Trade Execution (Simulation)
        transaction_preview = simulator.create_transaction_preview(final_recommendation, safety_summary, system_state)
        
        # 4. User Interaction (Simulated)
        # ---------------------------------------------------------------------
        print("\n" + "="*80)
        print("  >>> TRADE RECOMMENDATION <<<")
        print(f"  Action:   {transaction_preview.action} {transaction_preview.token.symbol}")
        print(f"  Amount:   ${transaction_preview.amount_in:.2f} USD for ~{transaction_preview.amount_out_est:.4f} tokens")
        print(f"  Reason:   {final_recommendation.reasoning}")
        print(f"  Est. Fee: ${transaction_preview.fees_usd:.2f}")
        print(f"  Slippage: {transaction_preview.slippage_percent:.2f}%")
        print("="*80)
        
        # In a real application, you would wait for user input here.
        # For this simulation, we will auto-accept valid recommendations.
        user_decision = "ACCEPT"
        logger.info(f"User decision (simulated): {user_decision}")

        if user_decision == "ACCEPT" and transaction_preview.action == "BUY":
            # Update the paper trading portfolio
            system_state = simulator.apply_update_to_state(transaction_preview, system_state)
        
        logger.info("--- Event Processing Complete ---")

    logger.info("--- System Shutting Down ---")
    print(f"\nFinal Simulated Portfolio: {system_state.portfolio}")
    print(f"Final Simulated USD Balance: ${system_state.usd_balance:.2f}")


if __name__ == "__main__":
    main()
