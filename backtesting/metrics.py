import math

import pandas as pd


def calculate_backtest_metrics(
    trade_history,
    equity_curve,
    initial_balance
):
    """
    Calculate performance statistics for a historical simulation.

    Drawdown includes the initial balance as the starting equity peak,
    so losses occurring before the first recorded candle are included.
    """

    try:
        initial_balance = float(initial_balance)
    except (TypeError, ValueError):
        raise ValueError("Initial balance must be numeric.")

    if not math.isfinite(initial_balance) or initial_balance <= 0:
        raise ValueError(
            "Initial balance must be finite and positive."
        )

    if trade_history is None:
        trade_history = pd.DataFrame()

    if equity_curve is None:
        equity_curve = pd.DataFrame()

    if not isinstance(trade_history, pd.DataFrame):
        raise TypeError("trade_history must be a pandas DataFrame.")

    if not isinstance(equity_curve, pd.DataFrame):
        raise TypeError("equity_curve must be a pandas DataFrame.")

    # --------------------------------------------------
    # TRADE STATISTICS
    # --------------------------------------------------

    total_trades = int(len(trade_history))

    if total_trades > 0:
        if "pnl" not in trade_history.columns:
            raise ValueError(
                "trade_history must contain a 'pnl' column."
            )

        pnl = pd.to_numeric(
            trade_history["pnl"],
            errors="coerce"
        )

        if pnl.isna().any() or not pnl.map(math.isfinite).all():
            raise ValueError(
                "Trade P&L values must be finite numbers."
            )

        winning = pnl[pnl > 0]
        losing = pnl[pnl < 0]

        winning_trades = int(len(winning))
        losing_trades = int(len(losing))
        breakeven_trades = int((pnl == 0).sum())

        total_pnl = float(pnl.sum())

        win_rate = (
            winning_trades / total_trades
        ) * 100.0

        average_trade_pnl = float(pnl.mean())

        average_winning_trade = (
            float(winning.mean())
            if not winning.empty else 0.0
        )

        average_losing_trade = (
            float(losing.mean())
            if not losing.empty else 0.0
        )

        gross_profit = float(winning.sum())
        gross_loss = abs(float(losing.sum()))

        if gross_loss > 0:
            profit_factor = gross_profit / gross_loss
        elif gross_profit > 0:
            profit_factor = float("inf")
        else:
            profit_factor = 0.0

        if "costs" in trade_history.columns:
            costs = pd.to_numeric(
                trade_history["costs"],
                errors="coerce"
            )

            if costs.isna().any() or not costs.map(math.isfinite).all():
                raise ValueError(
                    "Trade cost values must be finite numbers."
                )

            total_costs = float(costs.sum())
        else:
            total_costs = 0.0

    else:
        winning_trades = 0
        losing_trades = 0
        breakeven_trades = 0

        total_pnl = 0.0
        win_rate = 0.0

        average_trade_pnl = 0.0
        average_winning_trade = 0.0
        average_losing_trade = 0.0

        gross_profit = 0.0
        gross_loss = 0.0
        profit_factor = 0.0
        total_costs = 0.0

    # --------------------------------------------------
    # ACCOUNT PERFORMANCE AND DRAWDOWN
    # --------------------------------------------------

    final_balance = initial_balance
    maximum_drawdown = 0.0

    if (
        not equity_curve.empty
        and "equity" in equity_curve.columns
    ):
        equity_values = pd.to_numeric(
            equity_curve["equity"],
            errors="coerce"
        )

        if equity_values.isna().any():
            raise ValueError(
                "Equity values must be valid numeric values."
            )

        if not equity_values.map(math.isfinite).all():
            raise ValueError(
                "Equity values must be finite numbers."
            )

        if (equity_values <= 0).any():
            raise ValueError(
                "Equity values must remain positive to calculate "
                "percentage drawdown."
            )

        final_balance = float(equity_values.iloc[-1])

        # Include the initial account balance as the first observation.
        # This captures drawdown that occurs before the first candle
        # recorded in the equity curve.
        equity_with_initial = pd.concat(
            [
                pd.Series([initial_balance]),
                equity_values.reset_index(drop=True)
            ],
            ignore_index=True
        )

        running_peak = equity_with_initial.cummax()

        drawdown = (
            (running_peak - equity_with_initial)
            / running_peak
        ) * 100.0

        maximum_drawdown = float(drawdown.max())

    return_percentage = (
        (final_balance - initial_balance)
        / initial_balance
    ) * 100.0

    # --------------------------------------------------
    # RETURN RESULTS
    # --------------------------------------------------

    return {
        "initial_balance": float(initial_balance),
        "final_balance": float(final_balance),
        "total_pnl": float(total_pnl),
        "return_percentage": float(return_percentage),
        "total_trades": total_trades,
        "winning_trades": winning_trades,
        "losing_trades": losing_trades,
        "breakeven_trades": breakeven_trades,
        "win_rate": float(win_rate),
        "average_trade_pnl": float(average_trade_pnl),
        "average_winning_trade": float(average_winning_trade),
        "average_losing_trade": float(average_losing_trade),
        "gross_profit": float(gross_profit),
        "gross_loss": float(gross_loss),
        "profit_factor": float(profit_factor),
        "maximum_drawdown": float(maximum_drawdown),
        "total_costs": float(total_costs)
    }
