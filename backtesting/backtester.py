import math
import pandas as pd

from backtesting.data_preparation import prepare_historical_data
from backtesting.metrics import calculate_backtest_metrics
from strategies.strategy_engine import run_strategy


class Backtester:

    def __init__(
        self,
        initial_balance=10000.0,
        position_units=1.0,
        spread=0.0,
        slippage=0.0,
        commission_per_unit=0.0,
        strategy_function=None
    ):

        parameters = {
            "initial_balance": initial_balance,
            "position_units": position_units,
            "spread": spread,
            "slippage": slippage,
            "commission_per_unit": commission_per_unit
        }

        for name, value in parameters.items():

            if not isinstance(value, (int, float)):
                raise ValueError(f"{name} must be numeric.")

            if not math.isfinite(value) or value < 0:
                raise ValueError(
                    f"{name} must be finite and non-negative."
                )

        if initial_balance == 0:
            raise ValueError("Initial balance must be positive.")

        if position_units == 0:
            raise ValueError("Position units must be positive.")

        self.initial_balance = float(initial_balance)
        self.position_units = float(position_units)

        self.spread = float(spread)
        self.slippage = float(slippage)
        self.commission_per_unit = float(
            commission_per_unit
        )

        self.strategy_function = (
            strategy_function or run_strategy
        )

        self.reset()

    # --------------------------------------------------
    # RESET
    # --------------------------------------------------

    def reset(self):

        self.trade_history = []
        self.equity_history = []

        self.current_position = None

        self.realized_pnl = 0.0
        self.total_costs = 0.0

    # --------------------------------------------------
    # EXECUTION COSTS
    # --------------------------------------------------

    def _commission(self):

        return (
            self.commission_per_unit
            * self.position_units
        )

    def _execution_adjustment(self):

        return (
            self.spread / 2
            + self.slippage
        )

    def _entry_price(self, market_price, direction):

        adjustment = self._execution_adjustment()

        if direction == "LONG":
            return market_price + adjustment

        return market_price - adjustment

    def _exit_price(self, market_price, direction):

        adjustment = self._execution_adjustment()

        if direction == "LONG":
            return market_price - adjustment

        return market_price + adjustment

    # --------------------------------------------------
    # SIGNAL GENERATION
    # --------------------------------------------------

    def _get_signal(self, historical_data):

        result = self.strategy_function(
            historical_data.copy()
        )

        if not isinstance(result, dict):
            raise ValueError(
                "Strategy must return a dictionary."
            )

        signal = str(
            result.get("signal", "HOLD")
        ).upper()

        if signal not in ["BUY", "SELL", "HOLD"]:
            return "HOLD"

        return signal

    # --------------------------------------------------
    # OPEN POSITION
    # --------------------------------------------------

    def _open_position(
        self,
        direction,
        market_price,
        timestamp
    ):

        if direction not in ["LONG", "SHORT"]:
            raise ValueError("Invalid position direction.")

        execution_price = self._entry_price(
            market_price,
            direction
        )

        entry_commission = self._commission()

        self.realized_pnl -= entry_commission
        self.total_costs += entry_commission

        self.current_position = {

            "direction": direction,

            "entry_price": execution_price,

            "market_entry_price": float(market_price),

            "entry_time": timestamp,

            "units": self.position_units,

            "entry_commission": entry_commission

        }

    # --------------------------------------------------
    # CALCULATE UNREALIZED PNL
    # --------------------------------------------------

    def _calculate_unrealized_pnl(self, market_price):

        if self.current_position is None:
            return 0.0

        position = self.current_position

        direction = position["direction"]

        entry_price = position["entry_price"]

        exit_price = self._exit_price(
            market_price,
            direction
        )

        units = position["units"]

        if direction == "LONG":

            pnl = (exit_price - entry_price) * units

        else:

            pnl = (entry_price - exit_price) * units

        # Estimate the commission required to close.
        pnl -= self._commission()

        return float(pnl)

    # --------------------------------------------------
    # CLOSE POSITION
    # --------------------------------------------------

    def _close_position(
        self,
        market_price,
        timestamp
    ):

        if self.current_position is None:
            return None

        position = self.current_position

        direction = position["direction"]

        entry_price = position["entry_price"]

        exit_price = self._exit_price(
            market_price,
            direction
        )

        units = position["units"]

        if direction == "LONG":

            gross_pnl = (
                exit_price - entry_price
            ) * units

        else:

            gross_pnl = (
                entry_price - exit_price
            ) * units

        exit_commission = self._commission()

        entry_commission = position[
            "entry_commission"
        ]

        trade_pnl = (
            gross_pnl
            - entry_commission
            - exit_commission
        )

        trade_costs = (
            entry_commission
            + exit_commission
        )

        self.realized_pnl += (
            gross_pnl - exit_commission
        )

        self.total_costs += exit_commission

        trade = {

            "direction": direction,

            "entry_time": position["entry_time"],

            "exit_time": timestamp,

            "market_entry_price": position[
                "market_entry_price"
            ],

            "entry_price": entry_price,

            "market_exit_price": float(market_price),

            "exit_price": exit_price,

            "units": units,

            "gross_pnl": float(gross_pnl),

            "costs": float(trade_costs),

            "pnl": float(trade_pnl)

        }

        self.trade_history.append(trade)

        self.current_position = None

        return trade

    # --------------------------------------------------
    # EQUITY
    # --------------------------------------------------

    def _calculate_equity(self, market_price):

        unrealized_pnl = (
            self._calculate_unrealized_pnl(
                market_price
            )
        )

        return (
            self.initial_balance
            + self.realized_pnl
            + unrealized_pnl
        )

    def _record_equity(self, timestamp, market_price):

        unrealized_pnl = (
            self._calculate_unrealized_pnl(
                market_price
            )
        )

        balance = (
            self.initial_balance
            + self.realized_pnl
        )

        equity = balance + unrealized_pnl

        self.equity_history.append({

            "timestamp": timestamp,

            "balance": float(balance),

            "equity": float(equity),

            "realized_pnl": float(self.realized_pnl),

            "unrealized_pnl": float(unrealized_pnl)

        })

    # --------------------------------------------------
    # EXECUTE PENDING ACTION
    # --------------------------------------------------

    def _execute_action(self, action, market_price, timestamp):

        if action is None:
            return

        if action == "BUY":

            if self.current_position is not None:

                if self.current_position["direction"] == "SHORT":

                    self._close_position(
                        market_price,
                        timestamp
                    )

                else:
                    return

            self._open_position(
                "LONG",
                market_price,
                timestamp
            )

        elif action == "SELL":

            if self.current_position is not None:

                if self.current_position["direction"] == "LONG":

                    self._close_position(
                        market_price,
                        timestamp
                    )

                else:
                    return

            self._open_position(
                "SHORT",
                market_price,
                timestamp
            )

        elif action == "CLOSE":

            self._close_position(
                market_price,
                timestamp
            )

    # --------------------------------------------------
    # MAIN BACKTEST
    # --------------------------------------------------

    def run(self, historical_data):

        self.reset()

        data = prepare_historical_data(
            historical_data
        )

        if len(data) < 2:

            raise ValueError(
                "At least two historical candles are required."
            )

        pending_action = None

        for index in range(len(data)):

            candle = data.iloc[index]

            current_open = float(candle["open"])
            current_close = float(candle["close"])

            timestamp = candle["timestamp"]

            # Execute the previous candle's signal.
            self._execute_action(
                pending_action,
                current_open,
                timestamp
            )

            pending_action = None

            # Record account equity at candle close.
            self._record_equity(
                timestamp,
                current_close
            )

            # No next candle exists after the last candle.
            if index == len(data) - 1:
                break

            # Use only historical information available so far.
            historical_prefix = data.iloc[
                :index + 1
            ].copy()

            signal = self._get_signal(
                historical_prefix
            )

            if self.current_position is None:

                if signal in ["BUY", "SELL"]:

                    pending_action = signal

            else:

                direction = self.current_position[
                    "direction"
                ]

                if direction == "LONG" and signal == "SELL":

                    pending_action = "SELL"

                elif direction == "SHORT" and signal == "BUY":

                    pending_action = "BUY"

        # Liquidate any remaining position at the final close.
        if self.current_position is not None:

            final_candle = data.iloc[-1]

            self._close_position(
                float(final_candle["close"]),
                final_candle["timestamp"]
            )

            self._record_equity(
                final_candle["timestamp"],
                float(final_candle["close"])
            )

        trades = pd.DataFrame(
            self.trade_history
        )

        equity_curve = pd.DataFrame(
            self.equity_history
        )

        metrics = calculate_backtest_metrics(
            trade_history=trades,
            equity_curve=equity_curve,
            initial_balance=self.initial_balance
        )

        metrics["total_costs"] = self.total_costs

        return {

            "trades": trades,

            "equity_curve": equity_curve,

            "metrics": metrics,

            "final_balance": (
                self.initial_balance
                + self.realized_pnl
            )

        }

    # --------------------------------------------------
    # PUBLIC SUMMARY
    # --------------------------------------------------

    def get_account_summary(self):

        return {

            "initial_balance": self.initial_balance,

            "current_balance": (
                self.initial_balance
                + self.realized_pnl
            ),

            "realized_pnl": self.realized_pnl,

            "total_costs": self.total_costs,

            "open_position": self.current_position

        }