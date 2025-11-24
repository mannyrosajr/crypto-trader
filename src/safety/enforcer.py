# src/safety/enforcer.py
"""
The Safety, Compliance, and Constraints Layer.

This is the most critical layer for preventing financial loss. It acts as a
final gatekeeper, verifying that any proposed trading recommendation complies
with all user-defined safety rules before it can proceed to the execution
simulation.
"""

import logging
from typing import Dict, List

from src.shared.data_models import TradingRecommendation, SafetySummary, SystemState

logger = logging.getLogger(__name__)

class SafetyEnforcer:
    """
    Enforces all safety constraints on trading recommendations.
    """

    def __init__(self, config: Dict):
        """
        Initializes the SafetyEnforcer.

        Args:
            config (Dict): The 'safety' section of the configuration.
        """
        self.config = config
        self.caps = self.config.get("spending_caps", {})
        self.denylist = self.config.get("token_denylist", [])
        logger.info("SafetyEnforcer initialized.")

    def validate(self, recommendation: TradingRecommendation, system_state: SystemState) -> SafetySummary:
        """
        Validates a trading recommendation against all safety rules.

        Args:
            recommendation (TradingRecommendation): The proposed action from the strategy engine.
            system_state (SystemState): The current state of the system's portfolio and balances.

        Returns:
            SafetySummary: An object detailing the results of all safety checks.
        """
        checks = []
        
        # We only care about BUY/SELL actions for safety checks.
        if recommendation.action in ["BUY", "SELL"]:
            # 1. Check token denylist
            checks.append(self._check_denylist(recommendation))
            
            # 2. Check spending caps (only for BUY orders)
            if recommendation.action == "BUY":
                checks.append(self._check_spending_caps(system_state))

            # TODO: Implement other checks from the specification:
            # - Circuit breakers
            # - Max exposure rules
            # - Cooldowns
            
        else: # HOLD action
            checks.append({
                "check": "Action Type",
                "status": "PASS",
                "details": "HOLD action requires no safety validation."
            })

        passed_all = all(check['status'] == 'PASS' for check in checks)
        
        if passed_all:
            logger.info(f"All safety checks passed for {recommendation.action} on {recommendation.token.symbol}")
        else:
            failed_checks = [c['check'] for c in checks if c['status'] == 'FAIL']
            logger.warning(f"Safety checks failed for {recommendation.action} on {recommendation.token.symbol}. "
                           f"Failures: {failed_checks}")

        return SafetySummary(passed_all_checks=passed_all, checks=checks)

    def _check_denylist(self, recommendation: TradingRecommendation) -> Dict:
        """Checks if the token is on the denylist."""
        if recommendation.token.address in self.denylist:
            return {
                "check": "Token Denylist",
                "status": "FAIL",
                "details": f"Token {recommendation.token.symbol} ({recommendation.token.address}) is on the denylist."
            }
        return {
            "check": "Token Denylist",
            "status": "PASS",
            "details": "Token is not on the denylist."
        }

    def _check_spending_caps(self, system_state: SystemState) -> Dict:
        """Checks if the proposed trade violates spending caps."""
        per_trade_cap = self.caps.get("per_trade_usd", float('inf'))
        
        # In this simulation, we assume every BUY trade is for the max allowed amount.
        # A real system would have the trade amount specified in the recommendation.
        proposed_trade_size = per_trade_cap
        
        if proposed_trade_size > system_state.usd_balance:
            return {
                "check": "Spending Caps",
                "status": "FAIL",
                "details": f"Proposed trade size (${proposed_trade_size}) exceeds available balance (${system_state.usd_balance})."
            }
            
        # TODO: Implement tracking of daily/weekly spend to check against those caps.
        
        return {
            "check": "Spending Caps",
            "status": "PASS",
            "details": f"Proposed trade size (${proposed_trade_size}) is within limits."
        }
