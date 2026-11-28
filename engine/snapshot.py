
from dataclasses import dataclass
from typing import Tuple, List, FrozenSet
from engine.models import Cell, Direction, GameState
from engine.creatures import GhostState

@dataclass(frozen=True)
class GameSnapshot:
    state: GameState
    score: int
    lives: int
    level: int
    level_timeout: float
    pacu_position: Tuple[int, int]
    pacu_direction: Direction | None
    ghosts: List[Tuple[Tuple[int, int], GhostState]]
    pacgums: FrozenSet[Tuple[int, int]]
    supergums: FrozenSet[Tuple[int, int]]
    edible_timer: float
    pacu_previous_position: Tuple[int, int]
    player_step_progress: float
    invincible: bool = False
    freeze: bool = False
    speed: bool = False
