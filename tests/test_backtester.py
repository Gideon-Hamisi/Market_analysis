import pandas as pd
import pytest

from backtesting.backtester import Backtester


def create_sample_data():

    return pd.DataFrame({

        "timestamp": pd.date_range(
            start="2026-01-01",
            periods=10,
            freq="h"
        ),

        "open": [
            100, 102, 104, 106, 108,
            110, 108, 106, 104, 102
        ],

        "high": [
            103, 105, 107, 109, 111,
            112, 110, 108, 106, 104
        ],

        "low": [
            99, 101, 103, 105, 107,
            107, 105, 103, 101, 99
        ],

        "close": [
            102, 104, 106, 108, 110,
            108, 106, 104, 102, 100
        ]

    })


# -----------------------------------------
# INITIALIZATION TESTS
# -----------------------------------------

def test_backtester_initialization():

    backtester = Backtester()

    assert backtester.initial_balance == 10000.0
    assert backtester.position_units == 1.0


def test_invalid_initial_balance():

    with pytest.raises(ValueError):

        Backtester(initial_balance=0)


def test_invalid_position_units():

    with pytest.raises(ValueError):

        Backtester(position_units=0)


def test_negative_transaction_cost():

    with pytest.raises(ValueError):

        Backtester(spread=-1)


# -----------------------------------------
# DATA VALIDATION
# -----------------------------------------

def test_backtester_requires_dataframe():

    backtester = Backtester()

    with pytest.raises(TypeError):

        backtester.run([100, 101, 102])


def test_backtester_requires_two_candles():

    backtester = Backtester()

    data = create_sample_data().iloc[:1]

    with pytest.raises(ValueError):

        backtester.run(data)


def test_backtester_requires_ohlc_columns():

    backtester = Backtester()

    data = pd.DataFrame({

        "timestamp": pd.date_range(
            "2026-01-01",
            periods=3,
            freq="h"
        ),

        "close": [100, 101, 102]

    })

    with pytest.raises(ValueError):

        backtester.run(data)


def test_backtester_rejects_duplicate_timestamps():

    data = create_sample_data()

    data.loc[1, "timestamp"] = data.loc[0, "timestamp"]

    backtester = Backtester()

    with pytest.raises(ValueError):

        backtester.run(data)


# -----------------------------------------
# BASIC BACKTEST TESTS
# -----------------------------------------

def test_backtester_returns_expected_structure():

    backtester = Backtester()

    result = backtester.run(create_sample_data())

    assert "trades" in result
    assert "equity_curve" in result
    assert "metrics" in result
    assert "final_balance" in result


def test_no_signal_produces_no_trades():

    def hold_strategy(df):

        return {"signal": "HOLD"}

    backtester = Backtester(
        strategy_function=hold_strategy
    )

    result = backtester.run(create_sample_data())

    assert result["trades"].empty

    assert result["metrics"]["total_trades"] == 0


def test_buy_signal_enters_on_next_candle_open():

    def buy_strategy(df):

        if len(df) == 1:
            return {"signal": "BUY"}

        return {"signal": "HOLD"}

    backtester = Backtester(
        strategy_function=buy_strategy
    )

    result = backtester.run(create_sample_data())

    assert not result["trades"].empty

    first_trade = result["trades"].iloc[0]

    assert first_trade["entry_price"] == 102


def test_backtester_tracks_equity():

    backtester = Backtester()

    result = backtester.run(create_sample_data())

    assert not result["equity_curve"].empty

    assert "equity" in result["equity_curve"].columns

    assert "balance" in result["equity_curve"].columns


def test_backtester_can_run_twice():

    backtester = Backtester()

    data = create_sample_data()

    first_result = backtester.run(data)

    second_result = backtester.run(data)

    assert (
        first_result["metrics"]["total_trades"]
        == second_result["metrics"]["total_trades"]
    )


# -----------------------------------------
# SHORT POSITION TESTS
# -----------------------------------------

def test_short_position_generates_trade():

    def short_strategy(df):

        if len(df) == 1:
            return {"signal": "SELL"}

        return {"signal": "HOLD"}

    backtester = Backtester(
        strategy_function=short_strategy
    )

    result = backtester.run(create_sample_data())

    assert not result["trades"].empty

    assert result["trades"].iloc[0]["direction"] == "SHORT"


# -----------------------------------------
# REVERSAL TESTS
# -----------------------------------------

def test_long_position_reverses_to_short():

    def reversal_strategy(df):

        if len(df) == 1:
            return {"signal": "BUY"}

        if len(df) == 3:
            return {"signal": "SELL"}

        return {"signal": "HOLD"}

    backtester = Backtester(
        strategy_function=reversal_strategy
    )

    result = backtester.run(create_sample_data())

    trades = result["trades"]

    assert len(trades) == 2

    assert trades.iloc[0]["direction"] == "LONG"

    assert trades.iloc[1]["direction"] == "SHORT"


def test_short_position_reverses_to_long():

    def reversal_strategy(df):

        if len(df) == 1:
            return {"signal": "SELL"}

        if len(df) == 3:
            return {"signal": "BUY"}

        return {"signal": "HOLD"}

    backtester = Backtester(
        strategy_function=reversal_strategy
    )

    result = backtester.run(create_sample_data())

    trades = result["trades"]

    assert len(trades) == 2

    assert trades.iloc[0]["direction"] == "SHORT"

    assert trades.iloc[1]["direction"] == "LONG"


# -----------------------------------------
# TRANSACTION COST TESTS
# -----------------------------------------

def test_spread_increases_transaction_costs():

    def buy_strategy(df):

        if len(df) == 1:
            return {"signal": "BUY"}

        return {"signal": "HOLD"}

    data = create_sample_data()

    no_cost_backtester = Backtester(
        strategy_function=buy_strategy
    )

    cost_backtester = Backtester(
        strategy_function=buy_strategy,
        spread=2.0
    )

    no_cost_result = no_cost_backtester.run(data)

    cost_result = cost_backtester.run(data)

    assert (
        cost_result["final_balance"]
        < no_cost_result["final_balance"]
    )


def test_commission_is_recorded():

    def buy_strategy(df):

        if len(df) == 1:
            return {"signal": "BUY"}

        return {"signal": "HOLD"}

    backtester = Backtester(
        strategy_function=buy_strategy,
        commission_per_unit=1.0
    )

    result = backtester.run(create_sample_data())

    assert result["metrics"]["total_costs"] == 2.0


def test_trade_records_include_costs():

    def buy_strategy(df):

        if len(df) == 1:
            return {"signal": "BUY"}

        return {"signal": "HOLD"}

    backtester = Backtester(
        strategy_function=buy_strategy,
        commission_per_unit=1.0
    )

    result = backtester.run(create_sample_data())

    trade = result["trades"].iloc[0]

    assert "gross_pnl" in trade
    assert "costs" in trade
    assert "pnl" in trade

    assert trade["costs"] == 2.0


# -----------------------------------------
# METRIC TESTS
# -----------------------------------------

def test_metrics_include_profit_factor():

    backtester = Backtester()

    result = backtester.run(create_sample_data())

    assert "profit_factor" in result["metrics"]

    assert "maximum_drawdown" in result["metrics"]

    assert "average_winning_trade" in result["metrics"]

    assert "average_losing_trade" in result["metrics"]


def test_account_summary():

    backtester = Backtester()

    summary = backtester.get_account_summary()

    assert summary["initial_balance"] == 10000.0

    assert summary["current_balance"] == 10000.0

    assert summary["open_position"] is None