from strategies.market_conditions import assess_market_conditions
from strategies.signal_generator import generate_signal


def run_strategy(
    df,
    buy_threshold=3,
    sell_threshold=-3
):
    """
    Execute the complete strategy engine.

    Args:
        df: Market DataFrame containing calculated indicators.
        buy_threshold: Minimum bullish score.
        sell_threshold: Minimum bearish score.

    Returns:
        dict: Market conditions and generated signal.
    """

    if df is None or df.empty:
        raise ValueError("Cannot run strategy on empty market data.")

    # Step 1: Assess market conditions
    market_analysis = assess_market_conditions(df)

    # Step 2: Generate signal
    signal_result = generate_signal(
        market_analysis,
        buy_threshold=buy_threshold,
        sell_threshold=sell_threshold
    )

    # Step 3: Combine results
    strategy_result = {
        "signal": signal_result["signal"],
        "score": signal_result["score"],
        "confidence": signal_result["confidence"],
        "status": signal_result["status"],
        "latest_price": market_analysis["latest_price"],
        "conditions": market_analysis["conditions"],
        "reasons": signal_result["reasons"]
    }

    return strategy_result