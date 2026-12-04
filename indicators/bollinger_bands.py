import pandas as pd


def calculate_bollinger_bands(
    data,
    period=20,
    std_dev=2
):

    # Validate input
    if "close" not in data.columns:
        raise ValueError("Missing close column.")

    if data.empty:
        raise ValueError("Cannot calculate Bollinger Bands on empty data.")

    if period <= 0:
        raise ValueError("Period must be positive.")

    if std_dev <= 0:
        raise ValueError("Standard deviation must be positive.")

    if data["close"].isna().any():
        raise ValueError("Close prices contain missing values.")

    result = data.copy()

    # Calculate Middle Band (SMA)
    result["bb_middle"] = result["close"].rolling(
        window=period,
        min_periods=period
    ).mean()

    # Calculate Standard Deviation
    rolling_std = result["close"].rolling(
        window=period,
        min_periods=period
    ).std(ddof=0)

    # Calculate Upper Band
    result["bb_upper"] = (
        result["bb_middle"] + (std_dev * rolling_std)
    )

    # Calculate Lower Band
    result["bb_lower"] = (
        result["bb_middle"] - (std_dev * rolling_std)
    )

    # Calculate Bandwidth
    result["bb_bandwidth"] = (
        (result["bb_upper"] - result["bb_lower"])
        / result["bb_middle"]
    ) * 100

    # Calculate %B
    band_range = result["bb_upper"] - result["bb_lower"]

    result["bb_percent_b"] = (
        (result["close"] - result["bb_lower"])
        / band_range
    )

    # Handle zero-width bands
    result.loc[
        band_range == 0,
        "bb_percent_b"
    ] = 0.5

    return result