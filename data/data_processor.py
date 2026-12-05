import pandas as pd
from pathlib import Path


REQUIRED_COLUMNS = [
    "timestamp",
    "open",
    "high",
    "low",
    "close",
    "volume"
]

EXCEL_EXTENSIONS = {".xlsx", ".xlsm"}
CSV_EXTENSIONS = {".csv"}


def load_market_data(file_path):

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Market data file not found: {file_path}"
        )

    extension = file_path.suffix.lower()

    # Load Excel files
    if extension in EXCEL_EXTENSIONS:

        df = pd.read_excel(
            file_path,
            engine="openpyxl"
        )

    # Load CSV files
    elif extension in CSV_EXTENSIONS:

        df = pd.read_csv(file_path)

    else:
        raise ValueError(
            f"Unsupported file format: {extension}. "
            "Supported formats: .xlsx, .xlsm, .csv"
        )

    # Standardize column names
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
    )

    # Check required columns
    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns: {missing}"
        )

    # Convert timestamp
    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce"
    )

    # Convert numeric columns
    numeric_columns = [
        "open",
        "high",
        "low",
        "close",
        "volume"
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Remove invalid records
    df = df.dropna(
        subset=REQUIRED_COLUMNS
    )

    # Remove duplicate timestamps
    df = df.drop_duplicates(
        subset=["timestamp"]
    )

    # Sort chronologically
    df = df.sort_values(
        "timestamp"
    ).reset_index(drop=True)

    return df


def validate_market_data(df):

    if df.empty:
        return False

    if not all(
        col in df.columns
        for col in REQUIRED_COLUMNS
    ):
        return False

    # Prices must be positive
    if (
        df[["open", "high", "low", "close"]] <= 0
    ).any().any():

        return False

    # Volume cannot be negative
    if (df["volume"] < 0).any():
        return False

    # Validate OHLC relationships
    valid_prices = (
        (df["high"] >= df["low"]) &
        (df["high"] >= df["open"]) &
        (df["high"] >= df["close"]) &
        (df["low"] <= df["open"]) &
        (df["low"] <= df["close"])
    )

    return bool(valid_prices.all())