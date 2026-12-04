import pandas as pd


def assess_market_conditions(df):
    """
    Interpret technical indicators and classify market conditions.

    Returns:
        dict: Current market conditions, indicator values and explanations.
    """

    required_columns = [
        "close",
        "ema_9",
        "ema_21",
        "ema_50",
        "rsi_14",
        "macd",
        "macd_signal",
        "macd_histogram",
        "bb_upper",
        "bb_lower",
        "volatility_20"
    ]

    # Validate input
    if df is None or df.empty:
        raise ValueError("Market data is empty.")

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing indicator columns: {missing_columns}"
        )

    latest = df.iloc[-1]

    conditions = {}
    reasons = []

    # ==========================================
    # 1. EMA TREND ANALYSIS
    # ==========================================

    ema_9 = latest["ema_9"]
    ema_21 = latest["ema_21"]
    ema_50 = latest["ema_50"]

    if pd.isna([ema_9, ema_21, ema_50]).any():

        conditions["ema"] = "insufficient_data"

    elif ema_9 > ema_21 > ema_50:

        conditions["ema"] = "bullish"
        reasons.append("EMA alignment indicates an upward trend.")

    elif ema_9 < ema_21 < ema_50:

        conditions["ema"] = "bearish"
        reasons.append("EMA alignment indicates a downward trend.")

    else:

        conditions["ema"] = "neutral"

    # ==========================================
    # 2. RSI MOMENTUM ANALYSIS
    # ==========================================

    rsi = latest["rsi_14"]

    if pd.isna(rsi):

        conditions["rsi"] = "insufficient_data"

    elif rsi >= 70:

        conditions["rsi"] = "overbought"
        reasons.append("RSI indicates strong upward momentum.")

    elif rsi <= 30:

        conditions["rsi"] = "oversold"
        reasons.append("RSI indicates strong downward momentum.")

    elif rsi > 50:

        conditions["rsi"] = "bullish_momentum"

    elif rsi < 50:

        conditions["rsi"] = "bearish_momentum"

    else:

        conditions["rsi"] = "neutral"

    # ==========================================
    # 3. MACD ANALYSIS
    # ==========================================

    macd = latest["macd"]
    macd_signal = latest["macd_signal"]
    macd_histogram = latest["macd_histogram"]

    if pd.isna([macd, macd_signal, macd_histogram]).any():

        conditions["macd"] = "insufficient_data"

    elif macd > macd_signal and macd_histogram > 0:

        conditions["macd"] = "bullish"
        reasons.append("MACD is above its signal line.")

    elif macd < macd_signal and macd_histogram < 0:

        conditions["macd"] = "bearish"
        reasons.append("MACD is below its signal line.")

    else:

        conditions["macd"] = "neutral"

    # ==========================================
    # 4. BOLLINGER BANDS ANALYSIS
    # ==========================================

    close = latest["close"]
    upper = latest["bb_upper"]
    lower = latest["bb_lower"]

    if pd.isna([close, upper, lower]).any():

        conditions["bollinger"] = "insufficient_data"

    elif close > upper:

        conditions["bollinger"] = "above_upper"
        reasons.append("Price is above the upper Bollinger Band.")

    elif close < lower:

        conditions["bollinger"] = "below_lower"
        reasons.append("Price is below the lower Bollinger Band.")

    else:

        conditions["bollinger"] = "inside_bands"

    # ==========================================
    # 5. VOLATILITY ANALYSIS
    # ==========================================

    volatility = latest["volatility_20"]

    historical_volatility = (
        df["volatility_20"]
        .dropna()
    )

    if (
        pd.isna(volatility)
        or len(historical_volatility) < 20
    ):

        conditions["volatility"] = "insufficient_data"

    else:

        low_threshold = historical_volatility.quantile(0.25)
        high_threshold = historical_volatility.quantile(0.75)

        if volatility <= low_threshold:

            conditions["volatility"] = "low"

        elif volatility >= high_threshold:

            conditions["volatility"] = "high"

        else:

            conditions["volatility"] = "normal"

    # ==========================================
    # RETURN MARKET CONDITIONS
    # ==========================================

    return {
        "conditions": conditions,
        "reasons": reasons,
        "latest_price": float(close)
    }