import pandas as pd

from strategies.market_conditions import assess_market_conditions


def test_bullish_market_conditions():

    df = pd.DataFrame({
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

    result = assess_market_conditions(df)

    assert result["conditions"]["ema"] == "bullish"
    assert result["conditions"]["rsi"] == "bullish_momentum"
    assert result["conditions"]["macd"] == "bullish"
    assert result["conditions"]["bollinger"] == "inside_bands"


def test_bearish_market_conditions():

    df = pd.DataFrame({
        "close": [95.0] * 100,
        "ema_9": [98.0] * 100,
        "ema_21": [99.0] * 100,
        "ema_50": [100.0] * 100,
        "rsi_14": [40.0] * 100,
        "macd": [-2.0] * 100,
        "macd_signal": [-1.0] * 100,
        "macd_histogram": [-1.0] * 100,
        "bb_upper": [100.0] * 100,
        "bb_lower": [90.0] * 100,
        "volatility_20": [0.5] * 100
    })

    result = assess_market_conditions(df)

    assert result["conditions"]["ema"] == "bearish"
    assert result["conditions"]["rsi"] == "bearish_momentum"
    assert result["conditions"]["macd"] == "bearish"


def test_empty_data():

    df = pd.DataFrame()

    try:
        assess_market_conditions(df)
        assert False, "Expected ValueError"

    except ValueError:
        assert True