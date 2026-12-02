from engine.snapshot import GameSnapshot


class MovementAnimation:
    def __init__(self) -> None:
        pass

    def reset_movement_animation(self) -> None:
        pass

    def get_ghost_visual_position(
        self, index: int, snapshot
    ) -> tuple[float, float]:
        position, previous_position, _ = snapshot.ghosts[index]
        progress = snapshot.ghost_step_progress

        row_diff = position.row - previous_position.row
        col_diff = position.col - previous_position.col

        distance = abs(row_diff) + abs(col_diff)

        if distance != 1:
            return float(position.row), float(position.col)

        return (
            previous_position.row + row_diff * progress,
            previous_position.col + col_diff * progress,
        )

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
