"""Shared deterministic fixtures for engine audits."""

from dataclasses import dataclass, field
import random
from typing import Sequence

from engine.creatures import Ghost, GhostState
from engine.gameengine import LevelSettings
from engine.grid import Grid
from engine.models import Cell, Direction
from shell.config import LevelConfig


@dataclass
class TestConfig:
    lives: int = 3
    seed: int = 42
    level_timeout: float = 90.0
    points_per_pacgum: int = 10
    points_per_super_pacgum: int = 50
    points_per_ghost: int = 200
    levels: Sequence[LevelSettings] = field(
        default_factory=lambda: [LevelConfig(5, 3)])


def make_ghost(cell: Cell, state: GhostState = GhostState.CHASE) -> Ghost:
    ghost = Ghost(cell, cell, random.Random(42), 1.0)
    ghost.change_state(state)
    return ghost


def small_grid(edges: int) -> Grid:
    cells = [[15, 15], [15, 15]]
    links = [(0, 0, Direction.EAST), (0, 0, Direction.SOUTH),
             (0, 1, Direction.SOUTH), (1, 0, Direction.EAST)]
    for bit, (row, col, direction) in enumerate(links):
        if edges & (1 << bit):
            cells[row][col] &= ~direction
            cells[row + direction.row_step][col + direction.col_step] &= (
                ~direction.opposite)
    return Grid(2, 2, cells)
