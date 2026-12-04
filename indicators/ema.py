import pandas as pd


def calculate_ema(
    data: pd.DataFrame,
    periods=(9, 21, 50)
) -> pd.DataFrame:
    """
    Calculate Exponential Moving Averages.

    Parameters:
        data: DataFrame containing a 'close' column.
        periods: EMA periods to calculate.

    Returns:
        DataFrame containing the original data
        and additional EMA columns.
    """

    if "close" not in data.columns:
        raise ValueError("DataFrame must contain a 'close' column.")

    if data.empty:
        raise ValueError("Cannot calculate EMA on empty data.")

    if not data["close"].notna().all():
        raise ValueError("Close prices contain missing values.")

    if not all(isinstance(p, int) and p > 0 for p in periods):
        raise ValueError("EMA periods must be positive integers.")

    result = data.copy()

    for period in periods:

        column_name = f"ema_{period}"

        result[column_name] = (
            result["close"]
            .ewm(
                span=period,
                adjust=False,
                min_periods=1
            )
            .mean()
        )

    return result
