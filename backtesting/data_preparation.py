import pandas as pd

from indicators.ema import calculate_ema
from indicators.rsi import calculate_rsi
from indicators.macd import calculate_macd
from indicators.bollinger_bands import calculate_bollinger_bands
from indicators.volatility import calculate_volatility


REQUIRED_COLUMNS = [
    "timestamp",
    "open",
    "high",
    "low",
    "close"
]


def prepare_historical_data(df):
    """
    Validate, sort and enrich historical OHLC market data.

    Returns:
        pd.DataFrame: Prepared historical data with indicators.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Historical data cannot be empty.")

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    data = df.copy()

    data["timestamp"] = pd.to_datetime(
        data["timestamp"],
        errors="coerce"
    )

    if data["timestamp"].isna().any():
        raise ValueError("Invalid timestamps found in historical data.")

    numeric_columns = ["open", "high", "low", "close"]

    for column in numeric_columns:
        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

    if data[numeric_columns].isna().any().any():
        raise ValueError("Invalid OHLC values found.")

    if (data[numeric_columns] <= 0).any().any():
        raise ValueError("OHLC prices must be positive.")

    if (data["high"] < data["low"]).any():
        raise ValueError("High price cannot be below low price.")

    if (
        (data["high"] < data["open"]) |
        (data["high"] < data["close"])
    ).any():
        raise ValueError("High price must contain open and close prices.")

    if (
        (data["low"] > data["open"]) |
        (data["low"] > data["close"])
    ).any():
        raise ValueError("Low price must contain open and close prices.")

    data = data.sort_values("timestamp").reset_index(drop=True)

    if data["timestamp"].duplicated().any():
        raise ValueError("Duplicate timestamps found.")

    # Calculate indicators.
    data = calculate_ema(data)
    data = calculate_rsi(data)
    data = calculate_macd(data)
    data = calculate_bollinger_bands(data)
    data = calculate_volatility(data)

    return data