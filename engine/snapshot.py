
from dataclasses import dataclass

from engine.creatures import GhostState
from engine.models import Cell, Direction, GameState


@dataclass(frozen=True)
class GameSnapshot:
    """Carry game state and interpolation data from the engine to the UI."""

    state: GameState
    score: int
    lives: int
    level: int
    level_timeout: float
    pacu_position: Cell
    pacu_direction: Direction | None
    ghosts: list[tuple[Cell, Cell, GhostState]]
    ghost_step_progress: float
    ghost_interval: float
    edible_interval: float
    pacgums: frozenset[Cell]
    supergums: frozenset[Cell]
    edible_timer: float
    pacu_previous_position: Cell
    player_step_progress: float
    invincible: bool = False
    freeze: bool = False
    speed: bool = False
