import pandas as pd
import pytest

from indicators.rsi import calculate_rsi


def test_rsi_output_column():

    prices = pd.DataFrame({
        "close": list(range(100, 131))
    })

    result = calculate_rsi(prices, period=14)

    assert "rsi_14" in result.columns


def test_rsi_range():

    prices = pd.DataFrame({
        "close": list(range(100, 131))
    })

    result = calculate_rsi(prices, period=14)

    valid_rsi = result["rsi_14"].dropna()

    assert ((valid_rsi >= 0) & (valid_rsi <= 100)).all()


def test_rsi_upward_prices():

    prices = pd.DataFrame({
        "close": list(range(100, 131))
    })

    result = calculate_rsi(prices, period=14)

    assert result["rsi_14"].iloc[-1] == pytest.approx(100)


def test_rsi_downward_prices():

    prices = pd.DataFrame({
        "close": list(range(130, 99, -1))
    })

    result = calculate_rsi(prices, period=14)

    assert result["rsi_14"].iloc[-1] == pytest.approx(0)
