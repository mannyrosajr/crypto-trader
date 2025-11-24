# src/execution/simulator.py
"""
The Trade Execution Interface (Simulation).

This layer is responsible for simulating the execution of a trade that has
been approved by all previous layers. It calculates the hypothetical outcome
of the trade, including slippage and fees, and generates a final preview for
the user.

**This layer does not and should not execute real trades.**
"""

import logging
from typing import Dict

from src.shared.data_models import TradingRecommendation, TransactionPreview, SafetySummary, SystemState

logger = logging.getLogger(__name__)

class TradeSimulator:
    """
    Simulates trade execution to preview outcomes without financial risk.
    """

    def __init__(self, config: Dict):
        """
        Initializes the TradeSimulator.

        Args:
            config (Dict): The main application configuration.
        """
        self.config = config
        self.safety_config = config.get("safety", {})
        logger.info("TradeSimulator initialized.")

    def create_transaction_preview(
        self,
        recommendation: TradingRecommendation,
        safety_summary: SafetySummary,
        system_state: SystemState
    ) -> TransactionPreview:
        """
        Generates a detailed preview of a simulated transaction.

        Args:
            recommendation (TradingRecommendation): The final, validated recommendation.
            safety_summary (SafetySummary): The results from the safety enforcer.
            system_state (SystemState): The current state of the system's portfolio.

        Returns:
            TransactionPreview: A data object summarizing the simulated trade for user review.
        """
        if recommendation.action == "BUY":
            return self._simulate_buy(recommendation, safety_summary, system_state)
        elif recommendation.action == "SELL":
            return self._simulate_sell(recommendation, safety_summary, system_state)
        else: # HOLD
            # This case should ideally be handled before reaching the execution layer,
            # but we handle it gracefully here.
            logger.info("Received HOLD recommendation, no transaction preview to generate.")
            # We can return a special object or None, but for now we'll create a "no-op" preview
            return TransactionPreview(
                token=recommendation.token,
                action="HOLD",
                amount_in=0,
                amount_out_est=0,
                price_impact_percent=0,
                slippage_percent=0,
                fees_usd=0,
                safety_summary=safety_summary
            )

    def _simulate_buy(
        self,
        recommendation: TradingRecommendation,
        safety_summary: SafetySummary,
        system_state: SystemState
    ) -> TransactionPreview:
        """Simulates a BUY order."""
        trade_size_usd = self.safety_config.get("spending_caps", {}).get("per_trade_usd", 100)
        
        # Ensure we don't spend more than we have
        amount_to_spend = min(trade_size_usd, system_state.usd_balance)
        
        # Get the current price from the recommendation's supporting data
        # A real system would fetch this from the latest snapshot
        price = recommendation.supporting_data.get('price_usd', 0)
        if price <= 0:
            logger.error("Cannot simulate buy with zero or negative price.")
            # Handle error case appropriately
            return None # Or a preview indicating failure

        # Simulate slippage and fees
        slippage_percent = 1.5 # Placeholder
        fees_usd = 0.50 # Placeholder
        
        amount_after_fees = amount_to_spend - fees_usd
        effective_price = price * (1 + slippage_percent / 100)
        
        amount_of_token_out = amount_after_fees / effective_price
        
        logger.info(f"Simulating BUY of {amount_of_token_out:.4f} {recommendation.token.symbol} "
                    f"for ${amount_to_spend:.2f}")

        return TransactionPreview(
            token=recommendation.token,
            action="BUY",
            amount_in=amount_to_spend,
            amount_out_est=amount_of_token_out,
            price_impact_percent=0.5, # Placeholder
            slippage_percent=slippage_percent,
            fees_usd=fees_usd,
            safety_summary=safety_summary
        )

    def _simulate_sell(
        self,
        recommendation: TradingRecommendation,
        safety_summary: SafetySummary,
        system_state: SystemState
    ) -> TransactionPreview:
        """Simulates a SELL order."""
        # TODO: Implement sell simulation logic.
        # This would involve checking the portfolio for the token, deciding how much to sell,
        # and calculating the expected return in USD.
        logger.warning("SELL simulation is not yet implemented.")
        return TransactionPreview(
            token=recommendation.token,
            action="SELL",
            amount_in=0,
            amount_out_est=0,
            price_impact_percent=0,
            slippage_percent=0,
            fees_usd=0,
            safety_summary=safety_summary
        )

    def apply_update_to_state(self, preview: TransactionPreview, state: SystemState) -> SystemState:
        """
        Applies the results of a simulated trade to the system state.
        This is for paper trading.
        """
        if preview.action == "BUY":
            state.usd_balance -= preview.amount_in
            token_address = preview.token.address
            if token_address not in state.portfolio:
                state.portfolio[token_address] = 0
            state.portfolio[token_address] += preview.amount_out_est
            logger.info(f"Updated paper portfolio: Bought {preview.amount_out_est:.4f} {preview.token.symbol}. "
                        f"New USD balance: ${state.usd_balance:.2f}")
        # TODO: Implement SELL logic
        return state
