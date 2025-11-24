# src/strategy/engine.py
"""
The Strategy and Decision Layer.

This layer implements the user-defined trading logic. It consumes analysis
scores and market data, evaluates them against a set of rules, and produces
a buy, sell, or hold recommendation.
"""

import logging
from typing import Dict, List

from src.strategy.models import StrategyInput, StrategyRecommendation

logger = logging.getLogger(__name__)

class StrategyEngine:
    """
    Applies user-defined trading strategies to generate recommendations.
    """

    def __init__(self, config: Dict):
        """
        Initializes the StrategyEngine.

        Args:
            config (Dict): The 'strategy' section of the configuration.
        """
        self.config = config
        self.active_profile_name = self.config.get("active_profile")
        self.profiles = self.config.get("profiles", {})
        
        if self.active_profile_name not in self.profiles:
            raise ValueError(f"Active strategy profile '{self.active_profile_name}' not found in config.")
            
        self.active_rules = self.profiles[self.active_profile_name]
        logger.info(f"StrategyEngine initialized with profile: '{self.active_profile_name}'")

    def evaluate(self, strategy_input: StrategyInput) -> StrategyRecommendation:
        """
        Evaluates the given data against the active strategy profile.

        Args:
            strategy_input (StrategyInput): The combined data from previous layers.

        Returns:
            StrategyRecommendation: The resulting trade recommendation.
        """
        # For this scaffold, we'll use a very simple rule evaluation.
        # A real implementation would use a more robust rule engine, possibly
        # allowing for complex, nested conditions.
        
        for rule in self.active_rules:
            condition = rule.get("condition")
            action = rule.get("action")

            # The 'default' rule is a catch-all if no other conditions match.
            if condition == "default":
                logger.debug(f"Applying default rule: {action}")
                return StrategyRecommendation(
                    token=strategy_input.snapshot.token,
                    action=action,
                    reasoning="Default rule applied.",
                    confidence=0.5,
                    strategy_name=self.active_profile_name
                )

            # Evaluate the condition string.
            # WARNING: Using eval() is dangerous with untrusted input. This is
            # safe here because the input comes from our own trusted config file.
            # A production system should use a safer evaluation method.
            try:
                # We build a context dict for the eval function
                eval_context = {
                    "analysis": strategy_input.scores,
                    "snapshot": strategy_input.snapshot,
                    "ai": strategy_input.ai_insights or {}
                }
                if eval(condition, {"__builtins__": {}}, eval_context):
                    reason = f"Condition '{condition}' was met."
                    logger.info(f"Strategy rule matched for {strategy_input.snapshot.token.symbol}. "
                                f"Action: {action}. Reason: {reason}")
                    return StrategyRecommendation(
                        token=strategy_input.snapshot.token,
                        action=action,
                        reasoning=reason,
                        confidence=0.85, # Placeholder confidence
                        strategy_name=self.active_profile_name
                    )
            except Exception as e:
                logger.error(f"Could not evaluate strategy condition '{condition}': {e}")
                # Fall through to the next rule or the default.

        # This part should ideally not be reached if a 'default' rule exists.
        return StrategyRecommendation(
            token=strategy_input.snapshot.token,
            action="HOLD",
            reasoning="No strategy rules matched.",
            confidence=0.5,
            strategy_name=self.active_profile_name
        )
