import pytest

from simulation.paper_trader import PaperTrader


@pytest.fixture
def trader():

    return PaperTrader(
        initial_balance=10000,
        max_open_positions=3,
        max_drawdown_pct=10
    )


def test_initial_account(trader):

    summary = trader.get_account_summary()

    assert summary["virtual_balance"] == 10000
    assert summary["equity"] == 10000
    assert summary["open_positions"] == 0


def test_open_long_position(trader):

    result = trader.open_position(
        direction="LONG",
        entry_price=100,
        units=10,
        virtual_value=1000
    )

    assert result["success"] is True

    assert result["position_id"] is not None


def test_open_short_position(trader):

    result = trader.open_position(
        direction="SHORT",
        entry_price=100,
        units=10,
        virtual_value=1000
    )

    assert result["success"] is True


def test_long_position_profit(trader):

    result = trader.open_position(
        "LONG", 100, 10, 1000
    )

    position_id = result["position_id"]

    pnl = trader.calculate_position_pnl(
        position_id,
        110
    )

    assert pnl == 100


def test_short_position_profit(trader):

    result = trader.open_position(
        "SHORT", 100, 10, 1000
    )

    position_id = result["position_id"]

    pnl = trader.calculate_position_pnl(
        position_id,
        90
    )

    assert pnl == 100


def test_update_market_price(trader):

    result = trader.open_position(
        "LONG", 100, 10, 1000
    )

    position_id = result["position_id"]

    update = trader.update_market_price(
        position_id,
        105
    )

    assert update["unrealized_pnl"] == 50


def test_close_position(trader):

    result = trader.open_position(
        "LONG", 100, 10, 1000
    )

    position_id = result["position_id"]

    closed = trader.close_position(
        position_id,
        110
    )

    assert closed["success"] is True

    assert trader.risk_manager.virtual_balance == 10100

    assert len(trader.trade_history) == 1


def test_trade_statistics(trader):

    result = trader.open_position(
        "LONG", 100, 10, 1000
    )

    trader.close_position(
        result["position_id"],
        110
    )

    stats = trader.get_trade_statistics()

    assert stats["total_trades"] == 1

    assert stats["winning_trades"] == 1

    assert stats["win_rate"] == 100


def test_reject_invalid_direction(trader):

    with pytest.raises(ValueError):

        trader.open_position(
            "INVALID", 100, 10, 1000
        )


def test_reject_invalid_entry_price(trader):

    with pytest.raises(ValueError):

        trader.open_position(
            "LONG", -100, 10, 1000
        )


def test_reject_position_when_risk_manager_locks(trader):

    result = trader.open_position(
        "LONG",
        100,
        20,
        2000
    )

    assert result["success"] is True

    trader.close_position(
        result["position_id"],
        50
    )

    assert trader.risk_manager.simulation_locked is True

    new_position = trader.open_position(
        "LONG",
        100,
        10,
        1000
    )

    assert new_position["success"] is False

    assert "locked" in new_position["message"].lower()