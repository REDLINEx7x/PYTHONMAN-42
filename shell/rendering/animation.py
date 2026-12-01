

class MovementAnimation:
    def __init__(self) -> None:
        self.ghost_previous_positions: dict[int, tuple[int, int]] = {}
        self.ghost_target_positions: dict[int, tuple[int, int]] = {}
        self.ghost_move_starts: dict[int, int] = {}

    def reset_movement_animation(self) -> None:

        self.ghost_previous_positions.clear()
        self.ghost_target_positions.clear()
        self.ghost_move_starts.clear()
