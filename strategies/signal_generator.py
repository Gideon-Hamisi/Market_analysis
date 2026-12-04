from typing import Any


# ==========================================
# CONFIGURATION
# ==========================================

DEFAULT_BUY_THRESHOLD = 3
DEFAULT_SELL_THRESHOLD = -3

# Maximum possible directional score: 5
MAX_SCORE = 5


# ==========================================
# SIGNAL GENERATOR
# ==========================================

def generate_signal(
    market_conditions: dict,
    buy_threshold: int = DEFAULT_BUY_THRESHOLD,
    sell_threshold: int = DEFAULT_SELL_THRESHOLD
) -> dict:
    """
    Generate BUY, SELL or HOLD based on market conditions.

    EMA and MACD have a weight of 2.
    RSI momentum has a weight of 1.

    Bollinger Bands provide contextual information.
    High volatility blocks directional signals.

    Confidence is a score-strength indicator, not
    a statistical probability of success.
    """

    if not isinstance(market_conditions, dict):
        raise TypeError("Market conditions must be a dictionary.")

    if buy_threshold <= 0:
        raise ValueError("Buy threshold must be positive.")

    if sell_threshold >= 0:
        raise ValueError("Sell threshold must be negative.")

    if abs(sell_threshold) != buy_threshold:
        raise ValueError(
            "Buy and sell thresholds must have equal absolute values."
        )

    conditions = market_conditions.get("conditions")

    if not isinstance(conditions, dict):
        raise ValueError("Missing or invalid market conditions.")

    required_conditions = [
        "ema",
        "rsi",
        "macd",
        "bollinger",
        "volatility"
    ]

    missing = [
        key for key in required_conditions
        if key not in conditions
    ]

    if missing:
        raise ValueError(
            f"Missing market conditions: {missing}"
        )

    score = 0
    reasons = []

    # ==========================================
    # 1. EMA SCORING
    # ==========================================

    if conditions["ema"] == "bullish":

        score += 2
        reasons.append("Bullish EMA alignment (+2).")

    elif conditions["ema"] == "bearish":

        score -= 2
        reasons.append("Bearish EMA alignment (-2).")

    # ==========================================
    # 2. RSI SCORING
    # ==========================================

    if conditions["rsi"] == "bullish_momentum":

        score += 1
        reasons.append("Bullish RSI momentum (+1).")

    elif conditions["rsi"] == "bearish_momentum":

        score -= 1
        reasons.append("Bearish RSI momentum (-1).")

    elif conditions["rsi"] == "overbought":

        reasons.append("RSI is overbought; caution is required.")

    elif conditions["rsi"] == "oversold":

        reasons.append("RSI is oversold; caution is required.")

    # ==========================================
    # 3. MACD SCORING
    # ==========================================

    if conditions["macd"] == "bullish":

        score += 2
        reasons.append("Bullish MACD confirmation (+2).")

    elif conditions["macd"] == "bearish":

        score -= 2
        reasons.append("Bearish MACD confirmation (-2).")

    # ==========================================
    # 4. BOLLINGER BAND CONTEXT
    # ==========================================

    if conditions["bollinger"] == "above_upper":

        reasons.append(
            "Price is above the upper Bollinger Band; "
            "possible extension."
        )

    elif conditions["bollinger"] == "below_lower":

        reasons.append(
            "Price is below the lower Bollinger Band; "
            "possible extension."
        )

    # ==========================================
    # 5. DATA VALIDATION
    # ==========================================

    if any(
        conditions[key] == "insufficient_data"
        for key in required_conditions
    ):

        return {
            "signal": "HOLD",
            "score": score,
            "confidence": 0.0,
            "reasons": reasons + [
                "Insufficient indicator data."
            ],
            "status": "insufficient_data"
        }

    # ==========================================
    # 6. VOLATILITY FILTER
    # ==========================================

    if conditions["volatility"] == "high":

        return {
            "signal": "HOLD",
            "score": score,
            "confidence": 0.0,
            "reasons": reasons + [
                "High volatility detected. "
                "Directional signals are temporarily blocked."
            ],
            "status": "high_volatility"
        }

    if conditions["volatility"] not in ["low", "normal"]:

        return {
            "signal": "HOLD",
            "score": score,
            "confidence": 0.0,
            "reasons": reasons + [
                "Volatility classification is unavailable."
            ],
            "status": "invalid_volatility"
        }

    # ==========================================
    # 7. GENERATE SIGNAL
    # ==========================================

    if score >= buy_threshold:

        signal = "BUY"
        status = "bullish"

    elif score <= sell_threshold:

        signal = "SELL"
        status = "bearish"

    else:

        signal = "HOLD"
        status = "neutral"

    # ==========================================
    # 8. CONFIDENCE SCORE
    # ==========================================

    confidence = round(
        (abs(score) / MAX_SCORE) * 100,
        2
    )

    if signal == "HOLD":
        reasons.append(
            "Directional score did not meet the required threshold."
        )

    return {
        "signal": signal,
        "score": score,
        "confidence": confidence,
        "reasons": reasons,
        "status": status
    }