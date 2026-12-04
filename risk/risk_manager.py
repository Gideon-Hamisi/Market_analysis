class RiskManager:
    """
    Risk management for an educational virtual paper-trading account.

    Features:
    - Virtual account balance
    - Position exposure monitoring
    - Maximum open positions
    - Drawdown monitoring
    - Simulation lock

    No broker connection or real trade execution.
    """

    def __init__(
        self,
        initial_balance=10000.0,
        max_open_positions=3,
        max_drawdown_pct=10.0
    ):

        if initial_balance <= 0:
            raise ValueError("Initial balance must be positive.")

        if max_open_positions < 1:
            raise ValueError(
                "Maximum positions must be at least 1."
            )

        if not 0 < max_drawdown_pct < 100:
            raise ValueError(
                "Maximum drawdown must be between 0 and 100."
            )

        self.initial_balance = float(initial_balance)

        self.virtual_balance = float(initial_balance)

        self.peak_balance = float(initial_balance)

        self.max_open_positions = int(max_open_positions)

        self.max_drawdown_pct = float(max_drawdown_pct)

        self.open_positions = {}

        self.total_realized_pnl = 0.0

        self.simulation_locked = False

    # ======================================
    # CHECK POSITION ELIGIBILITY
    # ======================================

    def can_open_position(
        self,
        position_id,
        virtual_value
    ):

        if self.simulation_locked:

            return (
                False,
                "Simulation is locked due to drawdown."
            )

        if position_id in self.open_positions:

            return (
                False,
                "Position ID already exists."
            )

        if virtual_value <= 0:

            return (
                False,
                "Virtual position value must be positive."
            )

        if len(self.open_positions) >= self.max_open_positions:

            return (
                False,
                "Maximum open positions reached."
            )

        current_exposure = sum(
            position["virtual_value"]
            for position in self.open_positions.values()
        )

        if current_exposure + virtual_value > self.virtual_balance:

            return (
                False,
                "Insufficient virtual balance for exposure."
            )

        return (
            True,
            "Position approved for paper simulation."
        )

    # ======================================
    # REGISTER VIRTUAL POSITION
    # ======================================

    def register_position(
        self,
        position_id,
        virtual_value
    ):

        approved, message = self.can_open_position(
            position_id,
            virtual_value
        )

        if not approved:

            return False, message

        self.open_positions[position_id] = {
            "virtual_value": float(virtual_value)
        }

        return (
            True,
            "Virtual position registered successfully."
        )

    # ======================================
    # CLOSE VIRTUAL POSITION
    # ======================================

    def close_position(
        self,
        position_id,
        simulated_pnl,
        account_equity=None
    ):

        if position_id not in self.open_positions:

            return (
                False,
                "Position not found."
            )

        self.open_positions.pop(position_id)

        self.virtual_balance += float(simulated_pnl)

        self.total_realized_pnl += float(simulated_pnl)

        equity = (
            self.virtual_balance
            if account_equity is None
            else float(account_equity)
        )

        self.update_equity(equity)

        return (
            True,
            "Virtual position closed successfully."
        )

    # ======================================
    # UPDATE ACCOUNT EQUITY
    # ======================================

    def update_equity(self, equity):

        equity = float(equity)

        self.peak_balance = max(
            self.peak_balance,
            equity
        )

        self._check_drawdown(equity)

        return {
            "equity": equity,
            "peak_equity": self.peak_balance,
            "drawdown_percentage": self.calculate_drawdown(
                equity
            ),
            "simulation_locked": self.simulation_locked
        }

    # ======================================
    # CALCULATE DRAWDOWN
    # ======================================

    def calculate_drawdown(self, equity=None):

        current_equity = (
            self.virtual_balance
            if equity is None
            else float(equity)
        )

        if self.peak_balance <= 0:

            return 0.0

        drawdown = (
            (self.peak_balance - current_equity)
            / self.peak_balance
        ) * 100

        return max(0.0, drawdown)

    # ======================================
    # CHECK DRAWDOWN LIMIT
    # ======================================

    def _check_drawdown(self, equity=None):

        drawdown = self.calculate_drawdown(equity)

        if drawdown >= self.max_drawdown_pct:

            self.simulation_locked = True

    # ======================================
    # ACCOUNT STATUS
    # ======================================

    def get_account_status(self):

        current_exposure = sum(
            position["virtual_value"]
            for position in self.open_positions.values()
        )

        return {

            "initial_balance": self.initial_balance,

            "virtual_balance": self.virtual_balance,

            "peak_balance": self.peak_balance,

            "total_realized_pnl": self.total_realized_pnl,

            "open_positions": len(self.open_positions),

            "maximum_positions": self.max_open_positions,

            "current_exposure": current_exposure,

            "drawdown_percentage": self.calculate_drawdown(),

            "max_drawdown_pct": self.max_drawdown_pct,

            "simulation_locked": self.simulation_locked

        }