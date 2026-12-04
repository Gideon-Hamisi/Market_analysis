from datetime import datetime, timezone

import pandas as pd

from risk.risk_manager import RiskManager


class PaperTrader:
    """
    Educational virtual paper-trading engine.

    Supports:
    - Virtual LONG and SHORT positions
    - Unrealized and realized P&L
    - Account equity monitoring
    - Risk management
    - Drawdown monitoring
    - Trade history
    - Equity curve history

    No real-money transactions are executed.
    """

    def __init__(
        self,
        initial_balance=10000.0,
        max_open_positions=3,
        max_drawdown_pct=10.0
    ):

        self.risk_manager = RiskManager(
            initial_balance=initial_balance,
            max_open_positions=max_open_positions,
            max_drawdown_pct=max_drawdown_pct
        )

        self.open_positions = {}
        self.trade_history = []
        self.trade_counter = 0

        # Equity history
        self.equity_history = []

        # Record initial account state
        self._record_equity("ACCOUNT_INITIALIZED")

    # ==================================================
    # EQUITY HISTORY
    # ==================================================

    def _record_equity(self, event="UPDATE"):
        """
        Record the current virtual account state.
        """

        account = self.risk_manager.get_account_status()

        unrealized_pnl = sum(
            position["unrealized_pnl"]
            for position in self.open_positions.values()
        )

        equity = (
            account["virtual_balance"] + unrealized_pnl
        )

        snapshot = {
            "timestamp": datetime.now(timezone.utc),
            "event": event,
            "virtual_balance": account["virtual_balance"],
            "equity": equity,
            "unrealized_pnl": unrealized_pnl,
            "realized_pnl": account["total_realized_pnl"],
            "drawdown_percentage": (
                self.risk_manager.calculate_drawdown(equity)
            ),
            "open_positions": len(self.open_positions)
        }

        self.equity_history.append(snapshot)

        return snapshot

    def get_equity_history(self):
        """
        Return equity history as a DataFrame.
        """

        if not self.equity_history:
            return pd.DataFrame()

        return pd.DataFrame(self.equity_history)

    # ==================================================
    # OPEN POSITION
    # ==================================================

    def open_position(
        self,
        direction,
        entry_price,
        units,
        virtual_value
    ):
        """
        Open a virtual LONG or SHORT position.

        Raises ValueError for invalid input.
        Returns a failure dictionary for risk-management rejection.
        """

        direction = str(direction).upper()

        if direction not in ["LONG", "SHORT"]:
            raise ValueError(
                "Direction must be LONG or SHORT."
            )

        try:
            entry_price = float(entry_price)
            units = float(units)
            virtual_value = float(virtual_value)

        except (TypeError, ValueError):
            raise ValueError(
                "Position values must be numeric."
            )

        if entry_price <= 0:
            raise ValueError(
                "Entry price must be positive."
            )

        if units <= 0:
            raise ValueError(
                "Units must be positive."
            )

        if virtual_value <= 0:
            raise ValueError(
                "Virtual value must be positive."
            )

        expected_value = entry_price * units

        if abs(expected_value - virtual_value) > 0.000001:
            raise ValueError(
                "Virtual value must equal entry price multiplied by units."
            )

        self.trade_counter += 1

        position_id = f"SIM-{self.trade_counter:04d}"

        # Register position with risk manager
        allowed, message = self.risk_manager.register_position(
            position_id,
            virtual_value
        )

        if not allowed:
            return {
                "success": False,
                "message": message
            }

        position = {
            "position_id": position_id,
            "direction": direction,
            "entry_price": entry_price,
            "current_price": entry_price,
            "units": units,
            "virtual_value": virtual_value,
            "unrealized_pnl": 0.0,
            "opened_at": datetime.now(timezone.utc)
        }

        self.open_positions[position_id] = position

        # Record equity event
        self._record_equity("POSITION_OPENED")

        return {
            "success": True,
            "message": "Virtual position opened successfully.",
            "position_id": position_id,
            "position": position.copy()
        }

    # ==================================================
    # CALCULATE POSITION P&L
    # ==================================================

    def calculate_position_pnl(
        self,
        position_id,
        market_price
    ):
        """
        Calculate unrealized P&L for a virtual position.
        """

        if position_id not in self.open_positions:
            return None

        try:
            market_price = float(market_price)

        except (TypeError, ValueError):
            raise ValueError(
                "Market price must be numeric."
            )

        if market_price <= 0:
            raise ValueError(
                "Market price must be positive."
            )

        position = self.open_positions[position_id]

        entry_price = position["entry_price"]
        units = position["units"]
        direction = position["direction"]

        if direction == "LONG":

            pnl = (
                market_price - entry_price
            ) * units

        else:

            pnl = (
                entry_price - market_price
            ) * units

        return float(pnl)

    # ==================================================
    # UPDATE MARKET PRICE
    # ==================================================

    def update_market_price(
        self,
        position_id,
        market_price
    ):
        """
        Update a virtual position using a new market price.
        """

        if position_id not in self.open_positions:
            return {
                "success": False,
                "message": "Position not found."
            }

        try:
            market_price = float(market_price)

        except (TypeError, ValueError):
            return {
                "success": False,
                "message": "Market price must be numeric."
            }

        if market_price <= 0:
            return {
                "success": False,
                "message": "Market price must be positive."
            }

        pnl = self.calculate_position_pnl(
            position_id,
            market_price
        )

        position = self.open_positions[position_id]

        position["current_price"] = market_price
        position["unrealized_pnl"] = pnl

        # Calculate total virtual account equity
        equity = self.calculate_equity()

        # Update risk manager
        risk_status = self.risk_manager.update_equity(
            equity
        )

        # Record equity history
        self._record_equity(
            "MARKET_PRICE_UPDATED"
        )

        return {
            "success": True,
            "position_id": position_id,
            "current_price": market_price,
            "unrealized_pnl": pnl,
            "equity": equity,
            "risk_status": risk_status
        }

    # ==================================================
    # CLOSE POSITION
    # ==================================================

    def close_position(
        self,
        position_id,
        exit_price
    ):
        """
        Close a virtual position and record its result.
        """

        if position_id not in self.open_positions:
            return {
                "success": False,
                "message": "Position not found."
            }

        try:
            exit_price = float(exit_price)

        except (TypeError, ValueError):
            return {
                "success": False,
                "message": "Exit price must be numeric."
            }

        if exit_price <= 0:
            return {
                "success": False,
                "message": "Exit price must be positive."
            }

        position = self.open_positions[position_id]

        # Calculate final P&L
        pnl = self.calculate_position_pnl(
            position_id,
            exit_price
        )

        # Calculate unrealized P&L from remaining positions
        remaining_unrealized_pnl = sum(
            item["unrealized_pnl"]
            for key, item in self.open_positions.items()
            if key != position_id
        )

        account = self.risk_manager.get_account_status()

        expected_equity = (
            account["virtual_balance"]
            + pnl
            + remaining_unrealized_pnl
        )

        # Close position through risk manager
        success, message = self.risk_manager.close_position(
            position_id,
            pnl,
            account_equity=expected_equity
        )

        if not success:
            return {
                "success": False,
                "message": message
            }

        # Determine trade outcome
        if pnl > 0:
            result = "WIN"

        elif pnl < 0:
            result = "LOSS"

        else:
            result = "BREAKEVEN"

        # Create completed trade record
        closed_trade = {
            "position_id": position_id,
            "direction": position["direction"],
            "entry_price": position["entry_price"],
            "exit_price": exit_price,
            "units": position["units"],
            "virtual_value": position["virtual_value"],
            "profit_loss": pnl,
            "result": result,
            "opened_at": position["opened_at"],
            "closed_at": datetime.now(timezone.utc)
        }

        self.trade_history.append(closed_trade)

        # Remove from open positions
        del self.open_positions[position_id]

        # Record equity after closing
        self._record_equity(
            "POSITION_CLOSED"
        )

        return {
            "success": True,
            "message": "Virtual position closed successfully.",
            "trade": closed_trade
        }

    # ==================================================
    # CALCULATE ACCOUNT EQUITY
    # ==================================================

    def calculate_equity(self):
        """
        Calculate total virtual account equity.

        Equity = Virtual Balance + Unrealized P&L
        """

        account = self.risk_manager.get_account_status()

        unrealized_pnl = sum(
            position["unrealized_pnl"]
            for position in self.open_positions.values()
        )

        return float(
            account["virtual_balance"] + unrealized_pnl
        )

    # ==================================================
    # TRADE STATISTICS
    # ==================================================

    def get_trade_statistics(self):
        """
        Calculate completed virtual trading statistics.
        """

        total_trades = len(self.trade_history)

        winning_trades = sum(
            1
            for trade in self.trade_history
            if trade["profit_loss"] > 0
        )

        losing_trades = sum(
            1
            for trade in self.trade_history
            if trade["profit_loss"] < 0
        )

        breakeven_trades = sum(
            1
            for trade in self.trade_history
            if trade["profit_loss"] == 0
        )

        total_realized_pnl = sum(
            trade["profit_loss"]
            for trade in self.trade_history
        )

        win_rate = (
            (winning_trades / total_trades) * 100
            if total_trades > 0
            else 0.0
        )

        return {
            "total_trades": total_trades,
            "winning_trades": winning_trades,
            "losing_trades": losing_trades,
            "breakeven_trades": breakeven_trades,
            "win_rate": win_rate,
            "total_realized_pnl": total_realized_pnl
        }

    # ==================================================
    # ACCOUNT SUMMARY
    # ==================================================

    def get_account_summary(self):
        """
        Return a complete virtual account summary.
        """

        account = self.risk_manager.get_account_status()

        unrealized_pnl = sum(
            position["unrealized_pnl"]
            for position in self.open_positions.values()
        )

        account["unrealized_pnl"] = unrealized_pnl

        account["equity"] = self.calculate_equity()

        account["completed_trades"] = len(
            self.trade_history
        )

        account["open_positions_details"] = list(
            self.open_positions.values()
        )

        return account

    # ==================================================
    # TRADE HISTORY
    # ==================================================

    def get_trade_history(self):
        """
        Return completed virtual trades as a DataFrame.
        """

        if not self.trade_history:
            return pd.DataFrame()

        return pd.DataFrame(
            self.trade_history
        )