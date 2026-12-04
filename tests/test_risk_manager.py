import pytest

from risk.risk_manager import RiskManager


def test_initial_account_balance():

    manager = RiskManager(initial_balance=10000)

    status = manager.get_account_status()

    assert status["virtual_balance"] == 10000
    assert status["open_positions"] == 0


def test_register_virtual_position():

    manager = RiskManager()

    success, message = manager.register_position(
        "SIM001",
        1000
    )

    assert success is True
    assert "successfully" in message

    assert manager.get_account_status()["open_positions"] == 1


def test_reject_duplicate_position():

    manager = RiskManager()

    manager.register_position("SIM001", 1000)

    success, message = manager.register_position(
        "SIM001",
        500
    )

    assert success is False
    assert "already exists" in message


def test_maximum_open_positions():

    manager = RiskManager(max_open_positions=2)

    manager.register_position("SIM001", 1000)
    manager.register_position("SIM002", 1000)

    success, message = manager.register_position(
        "SIM003",
        1000
    )

    assert success is False
    assert "Maximum" in message


def test_close_virtual_position():

    manager = RiskManager()

    manager.register_position("SIM001", 1000)

    success, message = manager.close_position(
        "SIM001",
        200
    )

    assert success is True

    assert manager.virtual_balance == 10200

    assert manager.total_realized_pnl == 200


def test_calculate_drawdown():

    manager = RiskManager()

    manager.virtual_balance = 9000

    drawdown = manager.calculate_drawdown()

    assert drawdown == 10.0


def test_simulation_locks_at_maximum_drawdown():

    manager = RiskManager(
        initial_balance=10000,
        max_drawdown_pct=10
    )

    manager.register_position("SIM001", 1000)

    manager.close_position("SIM001", -1000)

    assert manager.simulation_locked is True


def test_locked_simulation_rejects_positions():

    manager = RiskManager(
        initial_balance=10000,
        max_drawdown_pct=10
    )

    manager.register_position("SIM001", 1000)

    manager.close_position("SIM001", -1000)

    success, message = manager.register_position(
        "SIM002",
        500
    )

    assert success is False
    assert "locked" in message.lower()