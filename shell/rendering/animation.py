from engine.gameengine import Engine, PLAYER_INTERVAL, SPEED_FACTOR


class MovementAnimation:
    def __init__(self) -> None:
        self.ghost_previous_positions: dict[int, tuple[int, int]] = {}
        self.ghost_target_positions: dict[int, tuple[int, int]] = {}
        self.ghost_move_starts: dict[int, int] = {}

    def reset_movement_animation(self) -> None:

        self.ghost_previous_positions.clear()
        self.ghost_target_positions.clear()
        self.ghost_move_starts.clear()

    def get_player_visual_position(
        self, engine: Engine
    ) -> tuple[float, float]:
        player = engine.pacu
        grid = engine.grid

        current = player.position
        direction = player.current_direction

        wanted = player.wanted_direction

        if wanted is not None and grid.can_move(current, wanted):
            direction = wanted

        if direction is None or not grid.can_move(current, direction):
            return float(current.row), float(current.col)

        next_cell = grid.neighbor(current, direction)

        player_interval = PLAYER_INTERVAL
        if engine.speed:
            player_interval *= SPEED_FACTOR

        if player_interval <= 0:
            return float(current.row), float(current.col)

        progress = max(
            0.0,
            min(1.0, engine.player_accumulator / player_interval),
        )

        smooth_row = current.row + (
            next_cell.row - current.row
        ) * progress

        smooth_col = current.col + (
            next_cell.col - current.col
        ) * progress

        return smooth_row, smooth_col
