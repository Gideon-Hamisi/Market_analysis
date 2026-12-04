import pandas as pd


def calculate_macd(
    data,
    fast_period=12,
    slow_period=26,
    signal_period=9
):

    # Validate input
    if "close" not in data.columns:
        raise ValueError("Missing close column.")

    if data.empty:
        raise ValueError("Cannot calculate MACD on empty data.")

    if data["close"].isna().any():
        raise ValueError("Close prices contain missing values.")

    if fast_period <= 0 or slow_period <= 0 or signal_period <= 0:
        raise ValueError("All periods must be positive.")

    if fast_period >= slow_period:
        raise ValueError(
            "Fast period must be smaller than slow period."
        )

    result = data.copy()

    # Calculate fast EMA
    ema_fast = result["close"].ewm(
        span=fast_period,
        adjust=False,
        min_periods=fast_period
    ).mean()

    # Calculate slow EMA
    ema_slow = result["close"].ewm(
        span=slow_period,
        adjust=False,
        min_periods=slow_period
    ).mean()

    # MACD Line
    result["macd"] = ema_fast - ema_slow

    # Signal Line
    result["macd_signal"] = result["macd"].ewm(
        span=signal_period,
        adjust=False,
        min_periods=signal_period
    ).mean()

    # MACD Histogram
    result["macd_histogram"] = (
        result["macd"] - result["macd_signal"]
    )

    return result