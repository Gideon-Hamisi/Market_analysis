import pandas as pd
import pytest

from strategies.strategy_engine import run_strategy


def create_bullish_data():

    return pd.DataFrame({
        "close": [105.0] * 100,
        "ema_9": [104.0] * 100,
        "ema_21": [103.0] * 100,
        "ema_50": [102.0] * 100,
        "rsi_14": [60.0] * 100,
        "macd": [2.0] * 100,
        "macd_signal": [1.0] * 100,
        "macd_histogram": [1.0] * 100,
        "bb_upper": [110.0] * 100,
        "bb_lower": [100.0] * 100,
        "volatility_20": [0.5] * 100
    })


def test_strategy_generates_buy():

    df = create_bullish_data()

    result = run_strategy(df)

    assert result["signal"] == "BUY"
    assert result["score"] == 5
    assert result["confidence"] == 100
    assert result["status"] == "bullish"


def test_strategy_generates_sell():

    df = create_bullish_data()

    df["ema_9"] = 98.0
    df["ema_21"] = 99.0
    df["ema_50"] = 100.0

    df["rsi_14"] = 40.0
    df["macd"] = -2.0
    df["macd_signal"] = -1.0
    df["macd_histogram"] = -1.0

    result = run_strategy(df)

    assert result["signal"] == "SELL"
    assert result["score"] == -5
    assert result["status"] == "bearish"


def test_strategy_generates_hold():

    df = create_bullish_data()

    df["ema_9"] = 104.0
    df["ema_21"] = 103.0
    df["ema_50"] = 102.0

    df["rsi_14"] = 40.0
    df["macd"] = 1.0
    df["macd_signal"] = 1.0
    df["macd_histogram"] = 0.0

    result = run_strategy(df)

    assert result["signal"] == "HOLD"
    assert result["score"] == 1


def test_strategy_rejects_empty_data():

    with pytest.raises(ValueError):

        run_strategy(pd.DataFrame())


def test_strategy_returns_market_conditions():

    df = create_bullish_data()

    result = run_strategy(df)

    assert "conditions" in result
    assert "ema" in result["conditions"]
    assert "rsi" in result["conditions"]
    assert "macd" in result["conditions"]
    assert "bollinger" in result["conditions"]
    assert "volatility" in result["conditions"]