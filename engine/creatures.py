import random
from enum import Enum
from engine.models import Cell, Direction
from engine.grid import Grid
from engine.bfs import path_finding

RESPAWN_DELAY = 5.0
UNREACHABLE = 1000000


class Player:
    """Track player position, heading, and a buffered turn request."""

    def __init__(self, start_cell: Cell) -> None:
        """Place the player at its spawn with no requested movement."""
        self.start_cell = start_cell
        self.position = start_cell
        self.previous_position = start_cell
        self.current_direction: Direction | None = None
        self.wanted_direction: Direction | None = None

    def set_next_direction(self, direction: Direction | None) -> None:
        """Remember the requested heading; None is ignored."""
        if direction is None:
            return
        self.wanted_direction = direction

    def update_position(self, grid: Grid) -> None:
        """Apply a legal buffered turn and move at most one cell."""
        self.previous_position = self.position
        wanted = self.wanted_direction
        if wanted is not None and grid.can_move(self.position, wanted):
            self.current_direction = wanted
        current = self.current_direction
        if current is None:
            return
        if grid.can_move(self.position, current):
            self.position = grid.neighbor(self.position, current)
        else:
            self.current_direction = None

    def reset(self) -> None:
        """Return to spawn and clear movement and interpolation history."""
        self.position = self.start_cell
        self.previous_position = self.start_cell
        self.current_direction = None
        self.wanted_direction = None


class GhostState(Enum):
    """Distinguish chasing, frightened, and temporarily eaten ghosts."""

    CHASE = 1
    FRIGHTENED = 2
    EATEN = 3


class Ghost:
    """Move through the maze and manage fleeing and delayed respawning."""

    def __init__(
        self, spawn_cell: Cell, home_corner: Cell,
        rng: random.Random, accuracy: float,
    ) -> None:
        """Initialize spawn, home corner, random source, and chase accuracy."""
        self.spawn_cell = spawn_cell
        self.home_corner = home_corner
        self.position = spawn_cell
        self.state = GhostState.CHASE
        self.current_direction = Direction.NORTH
        self.previous_position = spawn_cell
        self.respawn_timer = 0.0
        self.accuracy = accuracy
        self.rng = rng

    def get_target_cell(self, player_position: Cell) -> Cell | None:
        """Return the player cell while chasing, otherwise None."""
        if self.state == GhostState.CHASE:
            return player_position
        return None

    def update_position(
        self, grid: Grid, player_position: Cell, ignore_pacu: bool = False,
    ) -> None:
        """Take one legal chase, flee, or wandering step unless eaten."""
        self.previous_position = self.position
        if self.state == GhostState.EATEN:
            return
        if ignore_pacu:
            self._wander(grid)
            return
        if self.state == GhostState.FRIGHTENED:
            self.run_away(grid, player_position)
            return
        dest = self.get_target_cell(player_position)

        if dest is None:
            self._wander(grid)

        else:
            if self.rng.random() < self.accuracy:

                path = path_finding(grid, self.position, dest)
                if path:
                    self.current_direction = path[0]
                    self.position = grid.neighbor(
                        self.position, self.current_direction
                    )
                    return
            self._wander(grid)

    def _wander(self, grid: Grid) -> None:
        """Take one random step, avoiding a U-turn when possible.

        Stays put if the ghost has nowhere to go.
        """
        moves = grid.open_neighbors(self.position)
        if not moves:
            return

        banned = self.current_direction.opposite
        valid_moves = [m for m in moves if m[0] != banned]
        if not valid_moves:
            valid_moves = moves

        chosen_direction, new_cell = self.rng.choice(valid_moves)
        self.current_direction = chosen_direction
        self.position = new_cell

    def run_away(self, grid: Grid, player_position: Cell) -> None:
        """Maximize distance from the player, reversing when safer."""
        moves = grid.open_neighbors(self.position)
        if not moves:
            return

        best_moves = []
        best_score = -1
        for direction, cell in moves:
            if cell == player_position:
                score = 0
            else:
                path = path_finding(grid, cell, player_position)
                score = len(path) if path else UNREACHABLE
            if best_score < score:
                best_score = score
                best_moves = [(direction, cell)]
            elif score == best_score:
                best_moves.append((direction, cell))

        # Avoid a U-turn only when another move is equally safe.
        forward_moves = [
            move for move in best_moves
            if move[0] != self.current_direction.opposite
        ]
        if forward_moves:
            best_moves = forward_moves

        # Break ties independently so overlapping ghosts can split up.
        best_direction, best_cell = self.rng.choice(best_moves)
        self.current_direction = best_direction
        self.position = best_cell

    def change_state(self, new_state: GhostState) -> None:
        """Set the ghost state without moving or changing its timers."""
        self.state = new_state

    def ghost_die(self) -> None:
        """Mark the ghost eaten and start its respawn countdown."""
        self.change_state(GhostState.EATEN)
        # self.position = self.home_corner
        self.respawn_timer = RESPAWN_DELAY

    def tick_respawn(self, dt: float, is_edible: bool) -> None:
        """Advance the respawn countdown by dt seconds.

        Does nothing unless the ghost is eaten. When the countdown
        reaches zero the ghost returns home as a normal ghost.

        Args:
            dt: Seconds elapsed, as given by the engine.
        """
        if self.state != GhostState.EATEN:
            return
        self.respawn_timer = max(0.0, self.respawn_timer - dt)
        if self.respawn_timer == 0.0:
            self.position = self.home_corner
            self.previous_position = self.position
            if is_edible:
                self.change_state(GhostState.FRIGHTENED)
            else:
                self.change_state(GhostState.CHASE)

    def reset(self) -> None:
        """Return home in chase state and clear the respawn countdown."""
        self.position = self.home_corner
        self.previous_position = self.position
        self.respawn_timer = 0.0
        self.change_state(GhostState.CHASE)
