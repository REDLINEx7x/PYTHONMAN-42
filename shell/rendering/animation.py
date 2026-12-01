from engine.snapshot import GameSnapshot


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
        self, snapshot: GameSnapshot
    ) -> tuple[float, float]:
        previous_row, previous_col = snapshot.pacu_previous_position
        current_row, current_col = snapshot.pacu_position
        progress = snapshot.player_step_progress

        row_diff = current_row - previous_row
        col_diff = current_col - previous_col

        distance = abs(row_diff) + abs(col_diff)

        if distance != 1:
            return float(current_row), float(current_col)

        row = previous_row + row_diff * progress
        col = previous_col + col_diff * progress

        return row, col
