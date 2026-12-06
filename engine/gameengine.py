import random
from typing import Final, NamedTuple, Protocol, Sequence
from engine.models import Cell, Direction, GameState
from engine.creatures import Ghost, GhostState, Player
from engine.snapshot import GameSnapshot
from engine.grid import Grid
from engine.adapter import _generate_grid
from engine.errors import EngineConfigError, GridError, InvalidInputError
from engine.difficulty import DifficultyProfile, compute_difficulty_profile

MAX_DT: Final = 0.2
PLAYER_INTERVAL: Final = 0.3
GHOST_EDIBLE_SLOWDOWN: Final = 2.0
SPEED_FACTOR: Final = 0.5
EDIBLE_DURATION: Final = 5.0
MAX_LIVES: Final = 9


class LevelSettings(Protocol):
    """Level dimensions required by the engine."""

    width: int
    height: int


class EngineConfig(Protocol):
    """Configuration values used by the game engine."""

    lives: int
    levels: Sequence[LevelSettings]
    seed: int
    level_timeout: float
    points_per_pacgum: int
    points_per_super_pacgum: int
    points_per_ghost: int


class LevelData(NamedTuple):
    grid: Grid
    player: Player
    ghosts: list[Ghost]
    pacgums: set[Cell]
    supergums: set[Cell]
    difficulty: DifficultyProfile


class Engine:
    def __init__(self, config: EngineConfig) -> None:
        self.config = config

        if self.config.lives < 1:
            raise EngineConfigError(
                "Cannot start game with fewer than 1 life."
            )
        if len(self.config.levels) == 0:
            raise EngineConfigError(
                "Configuration must have at least one level."
            )

        self._level_rng = random.Random(self.config.seed)
        self._ghost_seed = self.config.seed + 1
        self._ghost_rng = random.Random(self._ghost_seed)
        self.score: int = 0
        self.level: int = 1
        self.lives: int = self.config.lives
        self.state: GameState = GameState.PLAYING

        data = self._build_level(self.level)
        self.grid: Grid = data.grid
        self.pacu: Player = data.player
        self.ghosts: list[Ghost] = data.ghosts
        self.death_snapshot: GameSnapshot | None = None
        self.pacgums: set[Cell] = data.pacgums
        self.supergums: set[Cell] = data.supergums
        self.difficulty: DifficultyProfile = data.difficulty

        self.level_timer: float = config.level_timeout
        self.edible_timer: float = 0.0
        self.player_accumulator: float = 0.0
        self.ghost_accumulator: float = 0.0
        self.speed: bool = False
        self.freeze: bool = False
        self.invincible: bool = False

    def _build_level(self, level: int) -> LevelData:
        level_config = self.config.levels[level - 1]
        if level == 1:
            seed = self.config.seed
        else:
            seed = self._level_rng.randrange(2**32)
        grid = _generate_grid(level_config.width, level_config.height, seed)
        player = Player(self._find_open_centre(grid))
        corners = grid.get_corners()
        difficulty = compute_difficulty_profile(
            level - 1, len(self.config.levels))
        ghosts = [
            Ghost(spawn_cell=c, home_corner=c, accuracy=difficulty.accuracy,
                  rng=self._ghost_rng) for c in corners]

        pacgums: set[Cell] = set()
        supergums: set[Cell] = set()
        reachable = self._get_reachable_cells(grid, player.start_cell)
        for cell in reachable:
            if cell == player.start_cell:
                continue
            if cell in corners:
                supergums.add(cell)
            else:
                pacgums.add(cell)

        return LevelData(grid, player, ghosts, pacgums, supergums, difficulty)

    def _load_level(self, level: int) -> None:
        data = self._build_level(level)
        self.level = level
        self.grid = data.grid
        self.pacu = data.player
        self.ghosts = data.ghosts
        self.pacgums = data.pacgums
        self.supergums = data.supergums
        self.level_timer = self.config.level_timeout
        self.edible_timer = 0.0
        self.player_accumulator = 0.0
        self.ghost_accumulator = 0.0
        self.state = GameState.PLAYING
        self.difficulty = data.difficulty

    def dt_update(self, dt: float) -> None:
        if dt <= 0:
            return
        if self.state != GameState.PLAYING:
            return
        dt = min(dt, MAX_DT)
        self.level_timer = max(0.0, self.level_timer - dt)
        old_interval = self.get_ghost_interval()
        self.edible_timer = max(0.0, self.edible_timer - dt)

        new_interval = self.get_ghost_interval()
        self.ghost_accumulator *= new_interval / old_interval

        if self.edible_timer <= 0:
            for ghost in self.ghosts:
                if ghost.state == GhostState.FRIGHTENED:
                    ghost.change_state(GhostState.CHASE)
        for ghost in self.ghosts:
            ghost.tick_respawn(dt, self.edible_timer > 0)
        # Respawning or losing edibility can create a collision even when
        # neither actor is due to move. Resolve it before either can leave.
        if self._handle_collisions():
            return
        self.player_accumulator += dt
        player_interval = PLAYER_INTERVAL
        if self.speed:
            player_interval *= SPEED_FACTOR
        while (
            self.state == GameState.PLAYING
            and self.player_accumulator >= player_interval
        ):
            self.player_accumulator -= player_interval
            self._move_player()
        if self.state != GameState.PLAYING:
            return

        if not self.freeze:
            self.ghost_accumulator += dt
        ghost_interval = self.get_ghost_interval()

        while (
            self.state == GameState.PLAYING
            and not self.freeze
            and self.ghost_accumulator >= ghost_interval
        ):
            self.ghost_accumulator -= ghost_interval
            self._move_ghosts()
        if self.state != GameState.PLAYING:
            return

        if self._check_win():
            return
        if self.level_timer <= 0:
            self._lose_life()

    def _move_player(self) -> None:
        self.pacu.update_position(self.grid)
        # Resolve contact before a pickup can change the ghosts' state.
        if self._handle_collisions():
            return
        if self.pacu.position in self.pacgums:
            self.pacgums.remove(self.pacu.position)
            self.score += self.config.points_per_pacgum
        if self.pacu.position in self.supergums:
            self.supergums.remove(self.pacu.position)
            self.score += self.config.points_per_super_pacgum
            old_interval = self.get_ghost_interval()
            self.edible_timer = EDIBLE_DURATION
            new_interval = self.get_ghost_interval()
            self.ghost_accumulator *= new_interval / old_interval
            for ghost in self.ghosts:
                if ghost.state != GhostState.EATEN:
                    ghost.change_state(GhostState.FRIGHTENED)
        if self.state == GameState.PLAYING:
            self._check_win()

    def _move_ghosts(self) -> None:
        for ghost in self.ghosts:
            ghost.update_position(
                self.grid, self.pacu.position,
                ignore_pacu=self.invincible,
            )
            if self._handle_collisions():
                return

    def _handle_collisions(self) -> bool:
        here = [g for g in self.ghosts if g.position == self.pacu.position]
        for ghost in here:
            if ghost.state == GhostState.FRIGHTENED:
                ghost.ghost_die()
                self.score += self.config.points_per_ghost
        if self.invincible:
            return False
        for ghost in here:
            if ghost.state == GhostState.CHASE:
                self._lose_life()
                return True
        return False

    def _lose_life(self) -> None:
        self.death_snapshot = self.get_snapshot()

        self.lives -= 1

        if self.lives <= 0:
            self.state = GameState.GAME_OVER
            return

        self.pacu.reset()

        for ghost in self.ghosts:
            ghost.reset()

        self.edible_timer = 0.0
        self.level_timer = self.config.level_timeout
        self.player_accumulator = 0.0
        self.ghost_accumulator = 0.0

    def _check_win(self) -> bool:
        if self.pacgums or self.supergums:
            return False
        if self.level == len(self.config.levels):
            self.state = GameState.GAME_WON
        else:
            self.state = GameState.LEVEL_WON
        return True

    def continue_game(self) -> None:
        if self.state == GameState.LEVEL_WON:
            self._load_level(self.level + 1)

    def get_player_step_progress(self) -> float:
        """Return interpolation progress for the last committed player step."""
        interval = PLAYER_INTERVAL
        if self.speed:
            interval *= SPEED_FACTOR
        return max(0.0, min(1.0, self.player_accumulator / interval))

    def get_ghost_interval(self) -> float:
        interval = self.difficulty.ghost_step_time
        if self.edible_timer > 0:
            interval *= GHOST_EDIBLE_SLOWDOWN
        return interval

    def get_ghost_step_progress(self) -> float:
        interval = self.get_ghost_interval()
        return max(0.0, min(1.0, self.ghost_accumulator / interval))

    def get_snapshot(self) -> GameSnapshot:
        ghosts_data = [
            (g.position, g.previous_position, g.state) for g in self.ghosts
        ]
        edible_int = self.difficulty.ghost_step_time * GHOST_EDIBLE_SLOWDOWN
        return GameSnapshot(
            state=self.state,
            score=self.score,
            lives=self.lives,
            level=self.level,
            level_timeout=self.level_timer,
            pacu_position=self.pacu.position,
            pacu_previous_position=self.pacu.previous_position,
            player_step_progress=self.get_player_step_progress(),
            pacu_direction=self.pacu.current_direction,
            ghosts=ghosts_data,
            ghost_step_progress=self.get_ghost_step_progress(),
            ghost_interval=self.difficulty.ghost_step_time,
            edible_interval=edible_int,
            pacgums=frozenset(self.pacgums),
            supergums=frozenset(self.supergums),
            edible_timer=self.edible_timer,
            invincible=self.invincible,
            freeze=self.freeze,
            speed=self.speed,
        )

    def set_direction(self, direction: Direction | None) -> None:
        """Pass the player's requested heading to the Player.

        Ignores None and ignores input while the game is not running.

        Raises:
            InvalidInputError: if direction is neither None nor a Direction.
        """
        if direction is not None and not isinstance(direction, Direction):
            raise InvalidInputError(f"Not a direction: {direction!r}")
        if self.state != GameState.PLAYING:
            return
        self.pacu.set_next_direction(direction)

    def toggle_invincible(self) -> None:
        self.invincible = not self.invincible

    def toggle_freeze(self) -> None:
        self.freeze = not self.freeze

    def toggle_speed(self) -> None:
        self.speed = not self.speed

    def add_extra_life(self) -> None:
        if self.state != GameState.PLAYING:
            return
        if self.lives < MAX_LIVES:
            self.lives += 1

    def skip_level(self) -> None:
        if self.state != GameState.PLAYING:
            return
        self.pacgums.clear()
        self.supergums.clear()
        self._check_win()

    def reset_cheats(self) -> None:
        if self.state != GameState.PLAYING:
            return

        self.invincible = False
        self.freeze = False
        self.speed = False
        if self.lives > 3:
            self.lives = 3

    def pause_game(self) -> None:
        if self.state == GameState.PLAYING:
            self.state = GameState.PAUSED

    def resume_game(self) -> None:
        if self.state == GameState.PAUSED:
            self.state = GameState.PLAYING

    def _get_reachable_cells(self, grid: Grid, start: Cell) -> set[Cell]:
        reachable: set[Cell] = {start}
        stack: list[Cell] = [start]

        while stack:
            current = stack.pop()
            for _, neighbor in grid.open_neighbors(current):
                if neighbor not in reachable:
                    reachable.add(neighbor)
                    stack.append(neighbor)
        return reachable

    def _find_open_centre(self, grid: Grid) -> Cell:
        center = grid.get_center()
        if grid.walls_here(center) < 15:
            return center

        best_cell: Cell | None = None
        best_distance: int | None = None
        for cell in grid.get_all_cells():
            if grid.walls_here(cell) == 15:
                continue
            distance = abs(cell.row - center.row) + abs(cell.col - center.col)
            if best_distance is None or distance < best_distance:
                best_distance = distance
                best_cell = cell

        if best_cell is None:
            raise GridError("Maze has no open cells for Pacu to spawn")
        return best_cell
