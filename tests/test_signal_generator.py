import pytest

from strategies.signal_generator import generate_signal


def create_conditions(
    ema="bullish",
    rsi="bullish_momentum",
    macd="bullish",
    bollinger="inside_bands",
    volatility="normal"
):

    return {
        "conditions": {
            "ema": ema,
            "rsi": rsi,
            "macd": macd,
            "bollinger": bollinger,
            "volatility": volatility
        }
    }


def test_bullish_signal():

    result = generate_signal(
        create_conditions()
    )

    assert result["signal"] == "BUY"
    assert result["score"] == 5
    assert result["confidence"] == 100


def test_bearish_signal():

    result = generate_signal(
        create_conditions(
            ema="bearish",
            rsi="bearish_momentum",
            macd="bearish"
        )
    )

    assert result["signal"] == "SELL"
    assert result["score"] == -5
    assert result["confidence"] == 100


def test_mixed_conditions_produce_hold():

    result = generate_signal(
        create_conditions(
            ema="bullish",
            rsi="bearish_momentum",
            macd="neutral"
        )
    )

    assert result["signal"] == "HOLD"
    assert result["score"] == 1


def test_high_volatility_blocks_signal():

    result = generate_signal(
        create_conditions(
            volatility="high"
        )
    )

    assert result["signal"] == "HOLD"
    assert result["status"] == "high_volatility"


def test_insufficient_data_produces_hold():

    result = generate_signal(
        create_conditions(
            ema="insufficient_data"
        )
    )

    assert result["signal"] == "HOLD"
    assert result["status"] == "insufficient_data"


def test_invalid_threshold():

    with pytest.raises(ValueError):

        generate_signal(
            create_conditions(),
            buy_threshold=-2
        )


def test_missing_conditions():

    with pytest.raises(ValueError):

        generate_signal({
            "conditions": {
                "ema": "bullish"
            }
        })