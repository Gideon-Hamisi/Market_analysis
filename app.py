import math

import pandas as pd
import streamlit as st
import plotly.graph_objects as go

from pathlib import Path

# ==========================================
# INDICATOR IMPORTS
# ==========================================

from indicators.ema import calculate_ema
from indicators.rsi import calculate_rsi
from indicators.macd import calculate_macd
from indicators.bollinger_bands import calculate_bollinger_bands
from indicators.volatility import calculate_volatility

# ==========================================
# DATA IMPORTS
# ==========================================

from data.data_processor import (
    load_market_data,
    validate_market_data
)

# ==========================================
# STRATEGY ENGINE
# ==========================================

from strategies.strategy_engine import run_strategy

# ==========================================
# PAPER TRADING
# ==========================================

from simulation.paper_trader import PaperTrader
from backtesting.backtester import Backtester


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "data" / "sample_data.xlsx"

st.set_page_config(
    page_title="Deriv Market Analysis Dashboard",
    page_icon="📊",
    layout="wide"
)


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def display_value(value, decimals=2, suffix=""):

    if value is None or pd.isna(value):

        return "N/A"

    return f"{value:,.{decimals}f}{suffix}"


def display_condition(value):

    if value is None:

        return "Unknown"

    return str(value).replace("_", " ").title()


# ==========================================
# DASHBOARD HEADER
# ==========================================

st.title("Deriv Market Analysis Dashboard")

st.caption(
    "Technical Analysis | Market Trends | "
    "Strategy Engine | Paper Trading Simulator"
)

st.info(
    "This dashboard provides educational market analysis "
    "and hypothetical paper-trading simulations. It does not "
    "execute real trades or guarantee market outcomes."
)


# ==========================================
# SIDEBAR SETTINGS
# ==========================================

st.sidebar.header("Dashboard Settings")

st.sidebar.write("Data Source")

st.sidebar.code(str(DATA_FILE))


# ==========================================
# LOAD MARKET DATA
# ==========================================

try:

    df = load_market_data(DATA_FILE)

    if df is None or df.empty:

        st.error("No market data available.")

        st.stop()

    if not validate_market_data(df):

        st.error("Invalid market data detected.")

        st.stop()

    df = df.copy()

    if "timestamp" in df.columns:

        df["timestamp"] = pd.to_datetime(
            df["timestamp"],
            errors="coerce"
        )

        df = df.dropna(
            subset=["timestamp"]
        )

        df = df.sort_values(
            "timestamp"
        ).reset_index(drop=True)

    else:

        df["timestamp"] = range(len(df))

    if df.empty:

        st.error(
            "No valid market records remain after cleaning."
        )

        st.stop()

except Exception as e:

    st.error(
        f"Error loading market data: {e}"
    )

    st.stop()


# ==========================================
# CALCULATE TECHNICAL INDICATORS
# ==========================================

try:

    df = calculate_ema(
        df,
        periods=(9, 21, 50)
    )

    df = calculate_rsi(
        df,
        period=14
    )

    df = calculate_macd(
        df,
        fast_period=12,
        slow_period=26,
        signal_period=9
    )

    df = calculate_bollinger_bands(
        df,
        period=20,
        std_dev=2
    )

    df = calculate_volatility(
        df,
        atr_period=14,
        volatility_period=20
    )

except Exception as e:

    st.error(
        f"Error calculating technical indicators: {e}"
    )

    st.stop()


# ==========================================
# RUN STRATEGY ENGINE
# ==========================================

try:

    strategy_result = run_strategy(df)

except Exception as e:

    st.error(
        f"Strategy Engine Error: {e}"
    )

    st.stop()


# ==========================================
# LATEST DATA
# ==========================================

latest = df.iloc[-1]


# ==========================================
# INITIALIZE PAPER TRADER
# ==========================================

if "paper_trader" not in st.session_state:

    st.session_state.paper_trader = PaperTrader(
        initial_balance=10000.0,
        max_open_positions=3,
        max_drawdown_pct=10.0
    )

paper_trader = st.session_state.paper_trader


# ==========================================
# BACKTESTING SESSION STATE
# ==========================================

if "backtest_result" not in st.session_state:
    st.session_state.backtest_result = None

if "backtest_completed" not in st.session_state:
    st.session_state.backtest_completed = False



# ==========================================
# MARKET OVERVIEW
# ==========================================

st.header("Market Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Latest Price",
    display_value(latest["close"], 4)
)

col2.metric(
    "Highest Price",
    display_value(df["high"].max(), 4)
)

col3.metric(
    "Lowest Price",
    display_value(df["low"].min(), 4)
)

col4.metric(
    "Total Records",
    f"{len(df):,}"
)


# ==========================================
# STRATEGY ENGINE DASHBOARD
# ==========================================

st.divider()

st.header("Strategy Engine")

st.caption(
    "Combined technical analysis using EMA, RSI, MACD, "
    "Bollinger Bands and volatility."
)

signal = strategy_result["signal"]

score = strategy_result["score"]

confidence = strategy_result["confidence"]

conditions = strategy_result["conditions"]

reasons = strategy_result["reasons"]

status = strategy_result["status"]


# ==========================================
# OVERALL STRATEGY ASSESSMENT
# ==========================================

st.subheader("Overall Strategy Assessment")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Strategy Signal",
    signal
)

col2.metric(
    "Strategy Score",
    f"{score:+d}"
)

col3.metric(
    "Signal Strength",
    f"{confidence:.1f}%"
)


# ==========================================
# SIGNAL STATUS
# ==========================================

if signal == "BUY":

    st.success(
        "Bullish conditions detected by the strategy engine."
    )

elif signal == "SELL":

    st.error(
        "Bearish conditions detected by the strategy engine."
    )

else:

    st.warning(
        "The strategy engine currently returns HOLD."
    )


# ==========================================
# INDICATOR CONDITIONS
# ==========================================

st.subheader("Indicator Conditions")

indicator_names = {

    "ema": "EMA",

    "rsi": "RSI",

    "macd": "MACD",

    "bollinger": "Bollinger Bands",

    "volatility": "Volatility"

}

condition_columns = st.columns(5)

for column, (key, label) in zip(
    condition_columns,
    indicator_names.items()
):

    value = conditions.get(
        key,
        "unknown"
    )

    column.metric(
        label,
        display_condition(value)
    )


# ==========================================
# STRATEGY REASONING
# ==========================================

st.subheader("Strategy Reasoning")

if reasons:

    for reason in reasons:

        st.write(f"• {reason}")

else:

    st.info(
        "No additional strategy explanations available."
    )


# ==========================================
# STRATEGY ENGINE DETAILS
# ==========================================

with st.expander("Strategy Engine Details"):

    st.write(
        f"**Status:** {status}"
    )

    st.write(
        f"**Latest Price:** "
        f"{display_value(strategy_result['latest_price'], 4)}"
    )

    st.write(
        f"**Strategy Score:** {score}"
    )

    st.write(
        f"**Signal Strength:** {confidence:.2f}%"
    )

    st.caption(
        "Signal strength measures the strategy score relative "
        "to its scoring scale. It is not a probability of success."
    )


# ==========================================
# PAPER TRADING SIMULATOR
# ==========================================

st.divider()

st.header("Paper Trading Simulator")

st.caption(
    "Virtual account for educational testing. "
    "No real money or broker transactions are involved."
)


# ==========================================
# ACCOUNT OVERVIEW
# ==========================================

account = paper_trader.get_account_summary()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Initial Balance",
    display_value(account["initial_balance"])
)

col2.metric(
    "Virtual Balance",
    display_value(account["virtual_balance"])
)

col3.metric(
    "Account Equity",
    display_value(account["equity"])
)

col4.metric(
    "Open Positions",
    account["open_positions"]
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Realized P&L",
    display_value(account["total_realized_pnl"])
)

col2.metric(
    "Unrealized P&L",
    display_value(account["unrealized_pnl"])
)

col3.metric(
    "Virtual Exposure",
    display_value(account["current_exposure"])
)


# ==========================================
# MARKET PRICE SIMULATION
# ==========================================

st.divider()

st.subheader("Historical Price Simulation")

simulated_price = st.number_input(
    "Hypothetical Market Price",
    min_value=0.000001,
    value=float(latest["close"]),
    step=0.01,
    format="%.5f"
)

if st.button(
    "Update Simulated Market Prices",
    width="stretch"
):

    positions = paper_trader.get_account_summary()[
        "open_positions_details"
    ]

    for position in positions:

        paper_trader.update_market_price(
            position["position_id"],
            simulated_price
        )

    st.success(
        "Simulated market prices updated."
    )

    st.rerun()


# ==========================================
# OPEN VIRTUAL POSITION
# ==========================================

st.divider()

st.subheader("Open a Simulated Position")

col1, col2, col3 = st.columns(3)

with col1:

    direction = st.selectbox(
        "Position Direction",
        ["LONG", "SHORT"]
    )

with col2:

    entry_price = st.number_input(
        "Entry Price",
        min_value=0.000001,
        value=float(simulated_price),
        step=0.01,
        format="%.5f"
    )

with col3:

    units = st.number_input(
        "Virtual Units",
        min_value=0.01,
        value=1.0,
        step=0.1
    )

virtual_value = entry_price * units

st.info(
    f"Estimated virtual exposure: {virtual_value:,.2f}"
)

if st.button(
    "Open Virtual Position",
    type="primary",
    width="stretch"
):

    try:

        result = paper_trader.open_position(
            direction=direction,
            entry_price=entry_price,
            units=units,
            virtual_value=virtual_value
        )

        if result["success"]:

            st.success(result["message"])

            st.write(
                f"Position ID: {result['position_id']}"
            )

        else:

            st.error(result["message"])

        st.rerun()

    except Exception as e:

        st.error(
            f"Position error: {e}"
        )


# ==========================================
# ACTIVE POSITIONS
# ==========================================

st.divider()

st.subheader("Active Virtual Positions")

account = paper_trader.get_account_summary()

positions = account["open_positions_details"]

if positions:

    positions_df = pd.DataFrame(positions)

    st.dataframe(
        positions_df,
        width="stretch",
        hide_index=True
    )

    position_ids = [

        position["position_id"]

        for position in positions

    ]

    selected_position = st.selectbox(
        "Select Position",
        position_ids
    )

    exit_price = st.number_input(
        "Hypothetical Exit Price",
        min_value=0.000001,
        value=float(simulated_price),
        step=0.01,
        format="%.5f"
    )

    if st.button(
        "Close Virtual Position",
        width="stretch"
    ):

        result = paper_trader.close_position(
            selected_position,
            exit_price
        )

        if result["success"]:

            st.success(result["message"])

            st.write(
                "Realized P&L: "
                f"{result['trade']['realized_pnl']:,.2f}"
            )

        else:

            st.error(result["message"])

        st.rerun()

else:

    st.info(
        "No active virtual positions."
    )


# ==========================================
# PERFORMANCE ANALYTICS
# ==========================================

st.divider()

st.subheader("Simulation Performance")

statistics = paper_trader.get_trade_statistics()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Completed Trades",
    statistics["total_trades"]
)

col2.metric(
    "Winning Trades",
    statistics["winning_trades"]
)

col3.metric(
    "Losing Trades",
    statistics["losing_trades"]
)

col4.metric(
    "Win Rate",
    f"{statistics['win_rate']:.2f}%"
)

col1, col2 = st.columns(2)

col1.metric(
    "Total Realized P&L",
    display_value(statistics["total_realized_pnl"])
)

col2.metric(
    "Breakeven Trades",
    statistics["breakeven_trades"]
)


# ==========================================
# TRADE HISTORY
# ==========================================

st.subheader("Completed Virtual Trades")

trade_history = paper_trader.get_trade_history()

if not trade_history.empty:

    st.dataframe(
        trade_history,
        width="stretch",
        hide_index=True
    )

else:

    st.info(
        "No completed virtual trades available."
    )


# ==========================================
# RISK MONITORING
# ==========================================

st.divider()

st.subheader("Virtual Account Risk Monitoring")

account = paper_trader.get_account_summary()

col1, col2, col3 = st.columns(3)

col1.metric(
    "Current Drawdown",
    f"{account['drawdown_percentage']:.2f}%"
)

col2.metric(
    "Maximum Drawdown",
    f"{paper_trader.risk_manager.max_drawdown_pct:.2f}%"
)

col3.metric(
    "Maximum Open Positions",
    account["maximum_positions"]
)

if account["simulation_locked"]:

    st.error(
        "SIMULATION LOCKED: The virtual account has "
        "reached its maximum drawdown limit."
    )

else:

    st.success(
        "Simulation active. Risk controls are operational."
    )


# ==========================================
# PRICE MOVEMENT & TECHNICAL INDICATORS
# ==========================================

st.divider()

st.header("Price Movement & Technical Indicators")

fig = go.Figure()

fig.add_trace(
    go.Candlestick(
        x=df["timestamp"],
        open=df["open"],
        high=df["high"],
        low=df["low"],
        close=df["close"],
        name="Price"
    )
)

# EMA 9

fig.add_trace(
    go.Scatter(
        x=df["timestamp"],
        y=df["ema_9"],
        mode="lines",
        name="EMA 9",
        line=dict(width=1.5)
    )
)

# EMA 21

fig.add_trace(
    go.Scatter(
        x=df["timestamp"],
        y=df["ema_21"],
        mode="lines",
        name="EMA 21",
        line=dict(width=1.5)
    )
)

# EMA 50

fig.add_trace(
    go.Scatter(
        x=df["timestamp"],
        y=df["ema_50"],
        mode="lines",
        name="EMA 50",
        line=dict(width=1.5)
    )
)

# BOLLINGER BANDS

fig.add_trace(
    go.Scatter(
        x=df["timestamp"],
        y=df["bb_upper"],
        mode="lines",
        name="BB Upper",
        line=dict(width=1, dash="dash")
    )
)

fig.add_trace(
    go.Scatter(
        x=df["timestamp"],
        y=df["bb_middle"],
        mode="lines",
        name="BB Middle",
        line=dict(width=1)
    )
)

fig.add_trace(
    go.Scatter(
        x=df["timestamp"],
        y=df["bb_lower"],
        mode="lines",
        name="BB Lower",
        line=dict(width=1, dash="dash")
    )
)

fig.update_layout(
    title="Historical Price Movement with EMA and Bollinger Bands",
    xaxis_title="Time",
    yaxis_title="Price",
    height=650,
    template="plotly_dark",
    xaxis_rangeslider_visible=False,
    hovermode="x unified"
)

st.plotly_chart(
    fig,
    width="stretch"
)


# ==========================================
# MARKET MOMENTUM
# ==========================================

st.header("Market Momentum")

latest_rsi = latest["rsi_14"]

if pd.isna(latest_rsi):

    st.warning(
        "Insufficient data to calculate RSI."
    )

elif latest_rsi >= 70:

    st.warning(
        f"RSI: {latest_rsi:.2f} | Overbought zone"
    )

elif latest_rsi <= 30:

    st.info(
        f"RSI: {latest_rsi:.2f} | Oversold zone"
    )

else:

    st.success(
        f"RSI: {latest_rsi:.2f} | Neutral zone"
    )


# ==========================================
# RSI CHART
# ==========================================

st.subheader("Relative Strength Index (RSI)")

rsi_fig = go.Figure()

rsi_fig.add_trace(
    go.Scatter(
        x=df["timestamp"],
        y=df["rsi_14"],
        mode="lines",
        name="RSI 14",
        line=dict(width=2)
    )
)

rsi_fig.add_hline(
    y=70,
    line_dash="dash",
    annotation_text="Overbought (70)"
)

rsi_fig.add_hline(
    y=30,
    line_dash="dash",
    annotation_text="Oversold (30)"
)

rsi_fig.add_hline(
    y=50,
    line_dash="dot",
    annotation_text="Neutral (50)"
)

rsi_fig.update_layout(
    title="RSI (14) - Momentum Indicator",
    xaxis_title="Time",
    yaxis_title="RSI Value",
    height=350,
    template="plotly_dark",
    yaxis=dict(range=[0, 100]),
    showlegend=True
)

st.plotly_chart(
    rsi_fig,
    width="stretch"
)


# ==========================================
# MACD CHART
# ==========================================

st.header("Moving Average Convergence Divergence")

macd_fig = go.Figure()

macd_fig.add_trace(
    go.Bar(
        x=df["timestamp"],
        y=df["macd_histogram"],
        name="MACD Histogram"
    )
)

macd_fig.add_trace(
    go.Scatter(
        x=df["timestamp"],
        y=df["macd"],
        mode="lines",
        name="MACD Line",
        line=dict(width=2)
    )
)

macd_fig.add_trace(
    go.Scatter(
        x=df["timestamp"],
        y=df["macd_signal"],
        mode="lines",
        name="Signal Line",
        line=dict(width=2)
    )
)

macd_fig.add_hline(
    y=0,
    line_dash="dash",
    annotation_text="Zero Line"
)

macd_fig.update_layout(
    title="MACD (12, 26, 9)",
    xaxis_title="Time",
    yaxis_title="MACD Value",
    height=400,
    template="plotly_dark",
    hovermode="x unified"
)

st.plotly_chart(
    macd_fig,
    width="stretch"
)


# ==========================================
# BOLLINGER BANDS ANALYSIS
# ==========================================

st.header("Bollinger Bands Analysis")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Upper Band",
    display_value(latest["bb_upper"], 4)
)

col2.metric(
    "Middle Band",
    display_value(latest["bb_middle"], 4)
)

col3.metric(
    "Lower Band",
    display_value(latest["bb_lower"], 4)
)

st.metric(
    "Bollinger Bandwidth",
    display_value(
        latest["bb_bandwidth"],
        2,
        "%"
    )
)

if (

    pd.isna(latest["bb_upper"])

    or pd.isna(latest["bb_lower"])

):

    st.warning(
        "Insufficient data for Bollinger Bands analysis."
    )

elif latest["close"] > latest["bb_upper"]:

    st.warning(
        "Price is above the upper Bollinger Band."
    )

elif latest["close"] < latest["bb_lower"]:

    st.warning(
        "Price is below the lower Bollinger Band."
    )

else:

    st.success(
        "Price is currently within the Bollinger Bands."
    )


# ==========================================
# VOLATILITY ANALYSIS
# ==========================================

st.header("Market Volatility Analysis")

volatility_fig = go.Figure()

volatility_fig.add_trace(
    go.Scatter(
        x=df["timestamp"],
        y=df["atr_14"],
        mode="lines",
        name="ATR 14",
        line=dict(width=2)
    )
)

volatility_fig.update_layout(
    title="Average True Range (ATR 14)",
    xaxis_title="Time",
    yaxis_title="ATR Value",
    height=350,
    template="plotly_dark",
    hovermode="x unified"
)

st.plotly_chart(
    volatility_fig,
    width="stretch"
)


# ==========================================
# ROLLING VOLATILITY CHART
# ==========================================

volatility_std_fig = go.Figure()

volatility_std_fig.add_trace(
    go.Scatter(
        x=df["timestamp"],
        y=df["volatility_20"],
        mode="lines",
        name="Rolling Volatility (20)",
        line=dict(width=2)
    )
)

volatility_std_fig.update_layout(
    title="Rolling Standard Deviation (20)",
    xaxis_title="Time",
    yaxis_title="Volatility (%)",
    height=350,
    template="plotly_dark",
    hovermode="x unified"
)

st.plotly_chart(
    volatility_std_fig,
    width="stretch"
)


# ==========================================
# CURRENT VOLATILITY METRICS
# ==========================================

st.subheader("Current Volatility Metrics")

col1, col2, col3 = st.columns(3)

col1.metric(
    "ATR (14)",
    display_value(latest["atr_14"], 5)
)

col2.metric(
    "ATR Percentage",
    display_value(
        latest["atr_percentage"],
        3,
        "%"
    )
)

col3.metric(
    "Rolling Volatility",
    display_value(
        latest["volatility_20"],
        3,
        "%"
    )
)


# ==========================================
# HISTORICAL MARKET DATA
# ==========================================

st.header("Market Data Records")

with st.expander("View Historical Market Data"):

    st.dataframe(
        df,
        width="stretch"
    )

# ==========================================================
# EQUITY CURVE AND DRAWDOWN MONITORING
# ==========================================================

st.divider()

st.header("📈 Equity Curve & Drawdown Monitoring")

equity_history = paper_trader.get_equity_history()

if not equity_history.empty:

    equity_history = equity_history.copy()

    equity_history["timestamp"] = pd.to_datetime(
        equity_history["timestamp"],
        utc=True
    )

    # ------------------------------------------
    # EQUITY CURVE
    # ------------------------------------------

    st.subheader("Virtual Account Equity")

    fig_equity = go.Figure()

    fig_equity.add_trace(
        go.Scatter(
            x=equity_history["timestamp"],
            y=equity_history["equity"],
            mode="lines",
            name="Account Equity",
            line=dict(width=2)
        )
    )

    fig_equity.add_trace(
        go.Scatter(
            x=equity_history["timestamp"],
            y=equity_history["virtual_balance"],
            mode="lines",
            name="Virtual Balance",
            line=dict(width=2, dash="dash")
        )
    )

    fig_equity.update_layout(
        title="Account Equity Over Time",
        xaxis_title="Time",
        yaxis_title="Virtual Account Value",
        hovermode="x unified",
        height=450,
        template="plotly_white"
    )

    st.plotly_chart(
        fig_equity,
        width="stretch"
    )

    # ------------------------------------------
    # DRAWDOWN HISTORY
    # ------------------------------------------

    st.subheader("Account Drawdown History")

    fig_drawdown = go.Figure()

    fig_drawdown.add_trace(
        go.Scatter(
            x=equity_history["timestamp"],
            y=equity_history["drawdown_percentage"],
            mode="lines",
            name="Drawdown",
            fill="tozeroy",
            line=dict(width=2)
        )
    )

    maximum_drawdown = (
        paper_trader.risk_manager.max_drawdown_pct
    )

    fig_drawdown.add_hline(
        y=maximum_drawdown,
        line_dash="dash",
        annotation_text="Maximum Drawdown Limit"
    )

    fig_drawdown.update_layout(
        title="Virtual Account Drawdown",
        xaxis_title="Time",
        yaxis_title="Drawdown (%)",
        height=400,
        template="plotly_white"
    )

    st.plotly_chart(
        fig_drawdown,
        width="stretch"
    )

    # ------------------------------------------
    # EQUITY HISTORY TABLE
    # ------------------------------------------

    with st.expander("View Detailed Equity History"):

        display_history = equity_history.sort_values(
            "timestamp",
            ascending=False
        )

        st.dataframe(
            display_history,
            width="stretch",
            hide_index=True
        )

else:

    st.info(
        "Equity history will appear when the paper-trading "
        "simulation records account activity."
    )

# ==========================================================
# HISTORICAL BACKTESTING DASHBOARD
# ==========================================================

st.divider()

st.header("Historical Backtesting Engine")

st.caption(
    "Evaluate the strategy against historical market data "
    "using a hypothetical account. This is an educational "
    "simulation, not a prediction or a real trading service."
)

st.subheader("Backtesting Configuration")

uploaded_backtest_file = st.file_uploader(
    "Upload Historical Market Data",
    type=["csv", "xlsx"],
    help="Required columns: timestamp, open, high, low, close."
)

col1, col2, col3 = st.columns(3)

with col1:
    backtest_balance = st.number_input(
        "Initial Virtual Balance",
        min_value=1.0,
        value=10000.0,
        step=1000.0,
        key="backtest_initial_balance"
    )

with col2:
    backtest_units = st.number_input(
        "Virtual Position Units",
        min_value=0.01,
        value=1.0,
        step=0.1,
        key="backtest_position_units"
    )

with col3:
    backtest_spread = st.number_input(
        "Hypothetical Spread",
        min_value=0.0,
        value=0.0,
        step=0.01,
        key="backtest_spread"
    )

col1, col2 = st.columns(2)

with col1:
    backtest_slippage = st.number_input(
        "Hypothetical Slippage",
        min_value=0.0,
        value=0.0,
        step=0.01,
        key="backtest_slippage"
    )

with col2:
    backtest_commission = st.number_input(
        "Hypothetical Commission Per Unit",
        min_value=0.0,
        value=0.0,
        step=0.01,
        key="backtest_commission"
    )

st.info(
    "Spread, slippage and commission are assumptions for this "
    "historical simulation. They are not verified broker charges."
)

if st.button(
    "Run Historical Backtest",
    type="primary",
    width="stretch",
    key="run_historical_backtest"
):
    if uploaded_backtest_file is None:
        st.warning("Upload a historical CSV or Excel file first.")
    else:
        try:
            file_name = uploaded_backtest_file.name.lower()

            if file_name.endswith(".csv"):
                historical_df = pd.read_csv(uploaded_backtest_file)
            else:
                historical_df = pd.read_excel(uploaded_backtest_file)

            if historical_df.empty:
                raise ValueError("The uploaded historical file is empty.")

            required_columns = {
                "timestamp", "open", "high", "low", "close"
            }
            missing_columns = required_columns.difference(
                historical_df.columns
            )

            if missing_columns:
                raise ValueError(
                    "Missing required columns: "
                    + ", ".join(sorted(missing_columns))
                )

            with st.spinner("Running historical simulation..."):
                backtester = Backtester(
                    initial_balance=float(backtest_balance),
                    position_units=float(backtest_units),
                    spread=float(backtest_spread),
                    slippage=float(backtest_slippage),
                    commission_per_unit=float(backtest_commission)
                )

                backtest_result = backtester.run(historical_df)

            st.session_state.backtest_result = backtest_result
            st.session_state.backtest_completed = True

            st.success(
                f"Backtest completed using {len(historical_df):,} "
                "historical records."
            )

        except Exception as exc:
            st.session_state.backtest_result = None
            st.session_state.backtest_completed = False
            st.error(f"Backtesting error: {exc}")

# ----------------------------------------------------------
# DISPLAY BACKTEST RESULTS
# ----------------------------------------------------------

if st.session_state.get("backtest_completed", False):

    result = st.session_state.backtest_result
    metrics = result["metrics"]
    trades = result["trades"]
    equity_curve = result["equity_curve"]

    st.divider()
    st.subheader("Backtesting Performance Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Initial Virtual Balance",
        display_value(metrics["initial_balance"])
    )
    col2.metric(
        "Final Virtual Balance",
        display_value(metrics["final_balance"])
    )
    col3.metric(
        "Total Trade P&L",
        display_value(metrics["total_pnl"])
    )
    col4.metric(
        "Historical Return",
        display_value(metrics["return_percentage"], 2, "%")
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Completed Trades", metrics["total_trades"])
    col2.metric("Winning Trades", metrics["winning_trades"])
    col3.metric("Losing Trades", metrics["losing_trades"])
    col4.metric(
        "Win Rate",
        display_value(metrics["win_rate"], 2, "%")
    )

    col1, col2, col3 = st.columns(3)

    profit_factor = metrics["profit_factor"]
    profit_factor_display = (
        "∞" if math.isinf(profit_factor)
        else display_value(profit_factor, 2)
    )

    col1.metric("Profit Factor", profit_factor_display)
    col2.metric(
        "Maximum Drawdown",
        display_value(metrics["maximum_drawdown"], 2, "%")
    )
    col3.metric(
        "Total Transaction Costs",
        display_value(metrics["total_costs"])
    )

    # ------------------------------------------------------
    # EQUITY CURVE
    # ------------------------------------------------------

    st.divider()
    st.subheader("Historical Equity Curve")

    if not equity_curve.empty:
        equity_plot = equity_curve.copy()
        equity_plot["timestamp"] = pd.to_datetime(
            equity_plot["timestamp"], errors="coerce"
        )

        equity_fig = go.Figure()

        equity_fig.add_trace(
            go.Scatter(
                x=equity_plot["timestamp"],
                y=equity_plot["equity"],
                mode="lines",
                name="Account Equity",
                line=dict(width=2)
            )
        )

        equity_fig.add_trace(
            go.Scatter(
                x=equity_plot["timestamp"],
                y=equity_plot["balance"],
                mode="lines",
                name="Virtual Balance",
                line=dict(width=1.5, dash="dash")
            )
        )

        equity_fig.update_layout(
            title="Historical Account Performance",
            xaxis_title="Timestamp",
            yaxis_title="Virtual Account Value",
            template="plotly_dark",
            height=450,
            hovermode="x unified"
        )

        st.plotly_chart(equity_fig, width="stretch")
    else:
        st.info("No equity observations were generated.")

    # ------------------------------------------------------
    # DRAWDOWN ANALYSIS
    # ------------------------------------------------------

    st.subheader("Historical Drawdown Analysis")

    if not equity_curve.empty:
        drawdown_df = equity_curve.copy()
        equity_values = pd.to_numeric(
            drawdown_df["equity"], errors="coerce"
        )
        running_peak = equity_values.cummax()

        drawdown_df["drawdown"] = (
            (running_peak - equity_values) / running_peak
        ) * 100

        drawdown_fig = go.Figure()

        drawdown_fig.add_trace(
            go.Scatter(
                x=drawdown_df["timestamp"],
                y=drawdown_df["drawdown"],
                mode="lines",
                name="Drawdown",
                fill="tozeroy"
            )
        )

        drawdown_fig.update_layout(
            title="Historical Account Drawdown",
            xaxis_title="Timestamp",
            yaxis_title="Drawdown (%)",
            template="plotly_dark",
            height=350
        )

        st.plotly_chart(drawdown_fig, width="stretch")

    # ------------------------------------------------------
    # TRADE ANALYSIS
    # ------------------------------------------------------

    st.divider()
    st.subheader("Historical Trade Analysis")

    if not trades.empty:
        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Average Trade P&L",
            display_value(metrics["average_trade_pnl"])
        )
        col2.metric(
            "Average Winning Trade",
            display_value(metrics["average_winning_trade"])
        )
        col3.metric(
            "Average Losing Trade",
            display_value(metrics["average_losing_trade"])
        )

        st.dataframe(
            trades,
            width="stretch",
            hide_index=True
        )

        trade_csv = trades.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Trade History",
            data=trade_csv,
            file_name="historical_backtest_trades.csv",
            mime="text/csv",
            width="stretch",
            key="download_backtest_trades"
        )
    else:
        st.info(
            "No completed trades were generated during this "
            "historical simulation."
        )

    # ------------------------------------------------------
    # EQUITY HISTORY DOWNLOAD
    # ------------------------------------------------------

    if not equity_curve.empty:
        equity_csv = equity_curve.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download Equity History",
            data=equity_csv,
            file_name="historical_backtest_equity.csv",
            mime="text/csv",
            width="stretch",
            key="download_backtest_equity"
        )

    # ------------------------------------------------------
    # COMPLETE METRICS
    # ------------------------------------------------------

    with st.expander("View Complete Backtesting Metrics"):
        metrics_df = pd.DataFrame(
            list(metrics.items()),
            columns=["Metric", "Value"]
        )

        st.dataframe(
            metrics_df,
            width="stretch",
            hide_index=True
        )

    st.caption(
        "These are historical simulation results based on the "
        "uploaded data and selected assumptions. They do not "
        "predict future performance."
    )



# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Deriv Market Analysis Dashboard | "
    "Technical Indicators | Strategy Engine | "
    "Educational Paper Simulation"
)