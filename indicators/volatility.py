import pandas as pd


def calculate_volatility(data, atr_period=14, volatility_period=20):

    # Validate required columns
    required_columns = ["high", "low", "close"]

    missing_columns = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    if data.empty:
        raise ValueError("Cannot calculate volatility on empty data.")

    if atr_period <= 0 or volatility_period <= 0:
        raise ValueError("Periods must be positive.")

    if data[required_columns].isna().any().any():
        raise ValueError("Market data contains missing values.")

    if (data["high"] < data["low"]).any():
        raise ValueError("High prices cannot be below low prices.")

    result = data.copy()

    # ==========================================
    # 1. TRUE RANGE
    # ==========================================

    previous_close = result["close"].shift(1)

    tr1 = result["high"] - result["low"]

    tr2 = (
        result["high"] - previous_close
    ).abs()

    tr3 = (
        result["low"] - previous_close
    ).abs()

    result["true_range"] = pd.concat(
        [tr1, tr2, tr3],
        axis=1
    ).max(axis=1)

    # ==========================================
    # 2. AVERAGE TRUE RANGE (ATR)
    # ==========================================

    result[f"atr_{atr_period}"] = (
        result["true_range"].ewm(
            alpha=1 / atr_period,
            adjust=False,
            min_periods=atr_period
        ).mean()
    )

    # ATR as percentage of closing price
    result["atr_percentage"] = (
        result[f"atr_{atr_period}"]
        / result["close"]
    ) * 100

    # ==========================================
    # 3. ROLLING STANDARD DEVIATION
    # ==========================================

    result["returns"] = result["close"].pct_change()

    result[f"volatility_{volatility_period}"] = (
        result["returns"].rolling(
            window=volatility_period,
            min_periods=volatility_period
        ).std() * 100
    )

    return result