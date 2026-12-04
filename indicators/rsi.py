import pandas as pd


def calculate_rsi(data, period=14):

    if "close" not in data.columns:
        raise ValueError("Missing close column.")

    if data.empty:
        raise ValueError("Cannot calculate RSI on empty data.")

    if period <= 0:
        raise ValueError("Period must be positive.")

    if data["close"].isna().any():
        raise ValueError("Close prices contain missing values.")

    result = data.copy()

    # Calculate price changes
    delta = result["close"].diff()

    # Separate gains and losses
    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)

    # Calculate average gains and losses
    avg_gain = gains.ewm(
        alpha=1 / period,
        adjust=False,
        min_periods=period
    ).mean()

    avg_loss = losses.ewm(
        alpha=1 / period,
        adjust=False,
        min_periods=period
    ).mean()

    # Calculate Relative Strength
    rs = avg_gain / avg_loss

    # Calculate RSI
    rsi_column = f"rsi_{period}"

    result[rsi_column] = 100 - (100 / (1 + rs))

    # Handle edge cases
    result.loc[
        (avg_loss == 0) & (avg_gain > 0),
        rsi_column
    ] = 100

    result.loc[
        (avg_gain == 0) & (avg_loss > 0),
        rsi_column
    ] = 0

    result.loc[
        (avg_gain == 0) & (avg_loss == 0),
        rsi_column
    ] = 50

    return result