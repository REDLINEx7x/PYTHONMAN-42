"""Headless collision tests: run with python -m unittest discover -v."""

import itertools
import random
import unittest
from dataclasses import dataclass, field
from typing import Sequence
from unittest.mock import patch

from engine.bfs import path_finding
from engine.creatures import Ghost, GhostState, Player, RESPAWN_DELAY
from engine.errors import (
    EngineConfigError,
    EngineError,
    GridError,
    InvalidInputError,
)
from engine.gameengine import EDIBLE_DURATION, Engine, LevelSettings
from engine.grid import Grid
from engine.models import Cell, Direction, GameState
from shell.config import ConfigLoader, LevelConfig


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
    """All sixteen undirected corridor layouts on a 2x2 grid."""
    cells = [[15, 15], [15, 15]]
    links = [(0, 0, Direction.EAST), (0, 0, Direction.SOUTH),
             (0, 1, Direction.SOUTH), (1, 0, Direction.EAST)]
    for bit, (row, col, direction) in enumerate(links):
        if edges & (1 << bit):
            cells[row][col] &= ~direction
            cells[row + direction.row_step][col + direction.col_step] &= (
                ~direction.opposite)
    return Grid(2, 2, cells)


class EngineErrorTests(unittest.TestCase):
    def test_invalid_engine_configuration_raises_engine_error(self) -> None:
        cases = (
            (TestConfig(lives=0), "fewer than 1 life"),
            (TestConfig(levels=[]), "at least one level"),
        )
        for config, message in cases:
            with self.subTest(message=message):
                with self.assertRaisesRegex(EngineConfigError, message):
                    Engine(config)

    def test_invalid_input_is_an_engine_error(self) -> None:
        self.assertTrue(issubclass(InvalidInputError, EngineError))

    def test_out_of_bounds_wall_lookup_explains_cell_and_grid(self) -> None:
        grid = Grid(2, 2, [[15, 15], [15, 15]])
        with self.assertRaisesRegex(
            GridError,
            r"Cell Cell\(row=-1, col=0\).*height=2, width=2",
        ):
            grid.walls_here(Cell(-1, 0))


class EngineRandomnessTests(unittest.TestCase):
    def setUp(self) -> None:
        self.grid = Grid(5, 3, [[0] * 5 for _ in range(3)])

    def _record_level_seeds(self, private_seed: int) -> list[int]:
        config = TestConfig(
            seed=42,
            levels=[LevelConfig(5, 3)] * 3,
        )
        seeds: list[int] = []

        def generate(width: int, height: int, seed: int) -> Grid:
            seeds.append(seed)
            return self.grid

        with patch("engine.gameengine._generate_grid", side_effect=generate):
            engine = Engine(config)
            engine._ghost_rng.seed(private_seed)
            engine.invincible = True
            for _ in range(10):
                engine._move_ghosts()
            engine._load_level(2)
            engine._load_level(3)

        return seeds

    def test_ghost_seed_does_not_change_later_level_seeds(self) -> None:
        self.assertEqual(
            self._record_level_seeds(private_seed=7),
            self._record_level_seeds(private_seed=99),
        )

    def test_same_ghost_seed_reproduces_ghost_positions(self) -> None:
        config = TestConfig()
        traces: list[list[tuple[Cell, ...]]] = []

        for _ in range(2):
            with patch(
                "engine.gameengine._generate_grid",
                return_value=self.grid,
            ):
                engine = Engine(config)
            engine.invincible = True
            trace = []
            for _ in range(10):
                engine._move_ghosts()
                trace.append(tuple(ghost.position for ghost in engine.ghosts))
            traces.append(trace)

        self.assertEqual(traces[0], traces[1])

    def test_ghost_seed_is_not_a_config_option(self) -> None:
        config = ConfigLoader.parse({"seed": 42, "ghost_seed": 1234})
        self.assertFalse(hasattr(config, "ghost_seed"))


class CollisionTests(unittest.TestCase):
    def setUp(self) -> None:
        # Real Engine initialization, with a deterministic maze only.
        self.grid = Grid(5, 3, [[0] * 5 for _ in range(3)])
        config = TestConfig()
        with patch('engine.gameengine._generate_grid', return_value=self.grid):
            self.engine = Engine(config)
        self.engine.ghosts = []
        self.engine.pacgums = {Cell(0, 4)}
        self.engine.supergums = set()

    def overlap(self, state: GhostState = GhostState.CHASE) -> Ghost:
        ghost = make_ghost(self.engine.pacu.position, state)
        self.engine.ghosts.append(ghost)
        return ghost

    def prepare_player_step(self) -> Cell:
        self.engine.pacu.set_next_direction(Direction.EAST)
        self.engine.player_accumulator = 0.1
        return Cell(1, 3)

    def test_all_overlapping_state_combinations(self) -> None:
        for states in itertools.product(GhostState, repeat=4):
            for invincible in (False, True):
                with self.subTest(states=states, invincible=invincible):
                    self.setUp()
                    e = self.engine
                    e.invincible = invincible
                    for state in states:
                        self.overlap(state)
                    lethal = GhostState.CHASE in states and not invincible
                    self.assertEqual(e._handle_collisions(), lethal)
                    self.assertEqual(e.lives, 3 - lethal)
                    self.assertEqual(e.score, states.count(
                        GhostState.FRIGHTENED) * e.config.points_per_ghost)

    def test_non_overlapping_ghosts_do_nothing(self) -> None:
        e = self.engine
        e.ghosts = [make_ghost(Cell(0, 0), state) for state in GhostState]
        self.assertFalse(e._handle_collisions())
        self.assertEqual((e.lives, e.score), (3, 0))

    def test_edible_ghost_scores_once_and_stays_eaten(self) -> None:
        ghost = self.overlap(GhostState.FRIGHTENED)
        for _ in range(3):
            self.engine._handle_collisions()
        self.assertEqual(self.engine.score, 200)
        self.assertEqual(ghost.state, GhostState.EATEN)
        self.assertEqual(ghost.respawn_timer, RESPAWN_DELAY)

    def test_collision_resets_life_state(self) -> None:
        e = self.engine
        ghost = make_ghost(Cell(0, 0))
        ghost.position = e.pacu.position = Cell(2, 2)
        e.ghosts = [ghost]
        e.pacu.current_direction = Direction.EAST
        e.pacu.wanted_direction = Direction.NORTH
        e.edible_timer = 2
        e.player_accumulator = e.ghost_accumulator = 0.15
        e.level_timer = 1
        e.score = 100
        e._handle_collisions()
        self.assertEqual(e.lives, 2)
        self.assertEqual(e.score, 100)
        self.assertEqual(e.pacu.position, e.pacu.start_cell)
        self.assertEqual(e.pacu.previous_position, e.pacu.start_cell)
        self.assertIsNone(e.pacu.current_direction)
        self.assertIsNone(e.pacu.wanted_direction)
        self.assertEqual(ghost.position, ghost.home_corner)
        self.assertEqual(ghost.state, GhostState.CHASE)
        self.assertEqual((e.player_accumulator, e.ghost_accumulator,
                          e.edible_timer), (0, 0, 0))
        self.assertEqual(e.level_timer, e.config.level_timeout)

    def test_final_life_collision_is_game_over(self) -> None:
        self.engine.lives = 1
        self.overlap()
        self.engine.dt_update(0.01)
        self.assertEqual(self.engine.state, GameState.GAME_OVER)
        self.assertEqual(self.engine.lives, 0)

    def test_overlap_resolved_without_movement(self) -> None:
        self.overlap()
        self.engine.dt_update(0.01)
        self.assertEqual(self.engine.lives, 2)

    def test_player_cannot_escape_existing_overlap(self) -> None:
        self.prepare_player_step()
        self.overlap()
        self.engine.dt_update(0.1)
        self.assertEqual(self.engine.lives, 2)
        self.assertEqual(self.engine.pacu.position,
                         self.engine.pacu.start_cell)

    def test_respawning_ghost_on_player_collides_immediately(self) -> None:
        for edible in (False, True):
            with self.subTest(edible=edible):
                self.setUp()
                e = self.engine
                ghost = self.overlap(GhostState.EATEN)
                ghost.position = Cell(0, 0)
                ghost.respawn_timer = 0.01
                e.edible_timer = 1 if edible else 0
                e.dt_update(0.01)
                self.assertEqual(e.lives, 3 if edible else 2)
                self.assertEqual(e.score, 200 if edible else 0)
                self.assertEqual(ghost.state, GhostState.EATEN if edible
                                 else GhostState.CHASE)

    def test_edibility_expiry_on_player_collides(self) -> None:
        self.overlap(GhostState.FRIGHTENED)
        self.engine.edible_timer = 0.01
        self.engine.dt_update(0.01)
        self.assertEqual((self.engine.lives, self.engine.score), (2, 0))

    def test_player_enters_ghost_cell(self) -> None:
        target = self.prepare_player_step()
        self.engine.ghosts = [make_ghost(target)]
        self.engine.dt_update(0.1)
        self.assertEqual(self.engine.lives, 2)

    def test_ghost_enters_stationary_player_cell(self) -> None:
        e = self.engine
        e.ghosts = [make_ghost(Cell(1, 3))]
        e.ghost_accumulator = e.difficulty.ghost_step_time
        e.dt_update(0.01)
        self.assertEqual(e.lives, 2)

    def test_head_on_swap_is_caught(self) -> None:
        e = self.engine
        target = self.prepare_player_step()
        e.ghosts = [make_ghost(target)]
        e.ghost_accumulator = e.difficulty.ghost_step_time
        e.dt_update(0.1)
        self.assertEqual(e.lives, 2)

    def test_following_into_vacated_cell_is_safe(self) -> None:
        e = self.engine
        self.prepare_player_step()
        e.ghosts = [make_ghost(Cell(1, 1))]
        e.ghost_accumulator = e.difficulty.ghost_step_time
        e.dt_update(0.1)
        self.assertEqual(e.lives, 3)
        self.assertEqual(e.ghosts[0].position, Cell(1, 2))

    def test_supergum_protects_before_destination_collision(self) -> None:
        e = self.engine
        target = self.prepare_player_step()
        e.supergums = {target}
        e.ghosts = [make_ghost(target) for _ in range(4)]
        e.dt_update(0.1)
        self.assertEqual((e.lives, e.score), (3, 850))
        self.assertEqual(e.edible_timer, EDIBLE_DURATION)
        self.assertTrue(all(g.state == GhostState.EATEN for g in e.ghosts))
        self.assertNotIn(target, e.supergums)

    def test_supergum_does_not_revive_eaten_ghost(self) -> None:
        e = self.engine
        target = self.prepare_player_step()
        ghost = make_ghost(target, GhostState.EATEN)
        ghost.respawn_timer = 3
        e.ghosts = [ghost]
        e.supergums = {target}
        e.dt_update(0.1)
        self.assertEqual(e.score, 50)
        self.assertEqual(ghost.state, GhostState.EATEN)
        self.assertAlmostEqual(ghost.respawn_timer, 2.9)

    def test_pacgum_scored_once_even_with_collision(self) -> None:
        e = self.engine
        target = self.prepare_player_step()
        e.pacgums.add(target)
        e.ghosts = [make_ghost(target)]
        e.dt_update(0.1)
        self.assertEqual((e.lives, e.score), (2, 10))
        self.assertNotIn(target, e.pacgums)

    def test_last_pellet_with_final_life_collision_is_game_over(self) -> None:
        e = self.engine
        target = self.prepare_player_step()
        e.pacgums = {target}
        e.ghosts = [make_ghost(target)]
        e.lives = 1
        e.dt_update(0.1)
        self.assertEqual(e.state, GameState.GAME_OVER)
        self.assertEqual(e.score, 10)

    def test_last_supergum_collision_wins(self) -> None:
        for levels in (1, 2):
            with self.subTest(levels=levels):
                self.setUp()
                e = self.engine
                e.config.levels = [LevelConfig(5, 3)] * levels
                target = self.prepare_player_step()
                e.pacgums.clear()
                e.supergums = {target}
                e.ghosts = [make_ghost(target)]
                e.dt_update(0.1)
                self.assertEqual(e.state, GameState.GAME_WON if levels == 1
                                 else GameState.LEVEL_WON)
                self.assertEqual((e.lives, e.score), (3, 250))

    def test_timeout_and_collision_cost_only_one_life(self) -> None:
        e = self.engine
        target = self.prepare_player_step()
        e.ghosts = [make_ghost(target)]
        e.level_timer = 0.01
        e.dt_update(0.1)
        self.assertEqual(e.lives, 2)

    def test_multiple_ghost_moves_stop_after_death(self) -> None:
        e = self.engine
        e.ghosts = [make_ghost(Cell(1, 3)), make_ghost(Cell(1, 1))]
        e.ghost_accumulator = 10
        e.dt_update(0.01)
        self.assertEqual(e.lives, 2)
        self.assertTrue(all(g.position == g.home_corner for g in e.ghosts))

    def test_freeze_does_not_disable_collisions(self) -> None:
        e = self.engine
        e.freeze = True
        target = self.prepare_player_step()
        e.ghosts = [make_ghost(target)]
        e.dt_update(0.1)
        self.assertEqual(e.lives, 2)

    def test_speed_does_not_skip_collision(self) -> None:
        e = self.engine
        e.speed = True
        e.pacu.set_next_direction(Direction.EAST)
        e.ghosts = [make_ghost(Cell(1, 3))]
        e.dt_update(0.1)
        self.assertEqual(e.lives, 2)

    def test_disabled_invincibility_resolves_overlap(self) -> None:
        e = self.engine
        e.invincible = True
        self.overlap()
        e.dt_update(0.01)
        self.assertEqual(e.lives, 3)
        e.toggle_invincible()
        e.dt_update(0.01)
        self.assertEqual(e.lives, 2)

    def test_inactive_states_and_nonpositive_dt_do_nothing(self) -> None:
        for state, dt in itertools.product(GameState, (-1, 0, 0.1)):
            if state == GameState.PLAYING and dt > 0:
                continue
            with self.subTest(state=state, dt=dt):
                self.setUp()
                self.overlap()
                self.engine.state = state
                before = self.engine.get_snapshot()
                self.engine.dt_update(dt)
                self.assertEqual(self.engine.get_snapshot(), before)

    def test_large_dt_clamped_and_collision_still_handled(self) -> None:
        self.overlap()
        self.engine.dt_update(100)
        self.assertEqual(self.engine.lives, 2)

    def test_frightened_ghost_moving_into_player_is_eaten(self) -> None:
        e = self.engine
        e.grid = Grid(2, 1, [[13, 7]])
        e.pacu = Player(Cell(0, 0))
        ghost = make_ghost(Cell(0, 1), GhostState.FRIGHTENED)
        e.ghosts = [ghost]
        e.edible_timer = 2
        e.ghost_accumulator = 1
        e.dt_update(0.01)
        self.assertEqual((e.lives, e.score), (3, 200))
        self.assertEqual(ghost.state, GhostState.EATEN)

    def test_supergum_refreshes_edibility_after_expiry(self) -> None:
        e = self.engine
        target = self.prepare_player_step()
        e.ghosts = [make_ghost(target, GhostState.FRIGHTENED)]
        e.edible_timer = 0.01
        e.supergums = {target}
        e.dt_update(0.1)
        self.assertEqual((e.lives, e.score), (3, 250))
        self.assertEqual(e.edible_timer, EDIBLE_DURATION)

    def test_early_collision_preserves_reset_timers(self) -> None:
        e = self.engine
        self.overlap()
        e.level_timer = 0.01
        e.dt_update(0.1)
        self.assertEqual(e.lives, 2)
        self.assertEqual(e.level_timer, e.config.level_timeout)
        self.assertEqual((e.player_accumulator, e.ghost_accumulator), (0, 0))

    def test_catch_up_steps_do_not_skip_intermediate_ghost(self) -> None:
        e = self.engine
        self.prepare_player_step()
        e.player_accumulator = 1
        e.ghosts = [make_ghost(Cell(1, 3))]
        e.dt_update(0.1)
        self.assertEqual(e.lives, 2)
        self.assertEqual(e.pacu.position, e.pacu.start_cell)


class WallCollisionTests(unittest.TestCase):
    def test_every_wall_mask_and_direction(self) -> None:
        for mask, direction in itertools.product(range(16), Direction):
            with self.subTest(mask=mask, direction=direction):
                cells = [[0] * 3 for _ in range(3)]
                cells[1][1] = mask
                for d in Direction:
                    if mask & d:
                        cells[1 + d.row_step][1 + d.col_step] |= d.opposite
                grid = Grid(3, 3, cells)
                start = Cell(1, 1)
                expected = not bool(mask & direction)
                self.assertEqual(grid.can_move(start, direction), expected)
                player = Player(start)
                player.set_next_direction(direction)
                player.update_position(grid)
                self.assertEqual(player.position, grid.neighbor(
                    start, direction) if expected else start)

    def test_boundaries_block_even_without_outer_wall_bits(self) -> None:
        for width, height in ((1, 1), (1, 4), (4, 1), (3, 3)):
            grid = Grid(width, height, [[0] * width for _ in range(height)])
            for cell in grid.get_all_cells():
                for direction in Direction:
                    with self.subTest(size=(width, height), cell=cell,
                                      direction=direction):
                        self.assertEqual(grid.can_move(cell, direction),
                                         grid.in_bounds(grid.neighbor(
                                             cell, direction)))

    def test_out_of_bounds_sources_cannot_move(self) -> None:
        grid = small_grid(15)
        for cell in (Cell(-1, 0), Cell(0, -1), Cell(2, 0), Cell(0, 2)):
            self.assertEqual(grid.open_neighbors(cell), [])

    def test_asymmetric_walls_rejected(self) -> None:
        for cells in ([[2, 0]], [[0, 8]], [[4], [0]], [[0], [1]]):
            with self.subTest(cells=cells), self.assertRaises(GridError):
                Grid(len(cells[0]), len(cells), cells)

    def test_blocked_turn_keeps_heading_until_turn_opens(self) -> None:
        grid = Grid(3, 2, [[0, 4, 0], [0, 1, 0]])
        player = Player(Cell(1, 0))
        player.current_direction = Direction.EAST
        player.set_next_direction(Direction.NORTH)
        player.position = Cell(1, 1)
        player.update_position(grid)
        self.assertEqual(player.position, Cell(1, 2))
        self.assertEqual(player.wanted_direction, Direction.NORTH)
        player.update_position(grid)
        self.assertEqual(player.position, Cell(0, 2))

    def test_blocked_heading_stops_player(self) -> None:
        player = Player(Cell(0, 0))
        player.current_direction = Direction.EAST
        player.update_position(Grid(1, 1, [[15]]))
        self.assertEqual(player.position, Cell(0, 0))
        self.assertIsNone(player.current_direction)

    def test_all_small_mazes_paths_and_ghost_moves_obey_walls(self) -> None:
        for edges in range(16):
            grid = small_grid(edges)
            for start, target in itertools.product(grid.get_all_cells(),
                                                   repeat=2):
                path = path_finding(grid, start, target)
                cursor = start
                for direction in path:
                    self.assertTrue(grid.can_move(cursor, direction))
                    cursor = grid.neighbor(cursor, direction)
                if path:
                    self.assertEqual(cursor, target)
                for state, accuracy in itertools.product(
                        GhostState, (0.0, 1.0)):
                    with self.subTest(edges=edges, start=start, target=target,
                                      state=state, accuracy=accuracy):
                        ghost = make_ghost(start, state)
                        ghost.accuracy = accuracy
                        ghost.update_position(grid, target)
                        legal = {c for _, c in grid.open_neighbors(start)}
                        legal.add(start)
                        self.assertIn(ghost.position, legal)
                        if state == GhostState.EATEN:
                            self.assertEqual(ghost.position, start)

    def test_dead_end_ghost_can_reverse(self) -> None:
        grid = Grid(2, 1, [[13, 7]])
        for state in (GhostState.CHASE, GhostState.FRIGHTENED):
            ghost = make_ghost(Cell(0, 1), state)
            ghost.current_direction = Direction.EAST
            ghost.accuracy = 0
            ghost.update_position(grid, Cell(0, 0))
            self.assertEqual(ghost.position, Cell(0, 0))


class GeneratedMazeTests(unittest.TestCase):
    def test_seeded_simulations_preserve_collision_invariants(self) -> None:
        for seed in range(12):
            with self.subTest(seed=seed):
                rng = random.Random(seed)
                engine = Engine(TestConfig(
                    seed=seed, levels=[LevelConfig(15, 11)]))
                engine._ghost_rng.seed(seed)
                engine.invincible = seed % 2 == 0
                engine.speed = seed % 3 == 0
                engine.freeze = seed % 4 == 0
                move_player = engine.pacu.update_position

                def checked_move(grid: Grid) -> None:
                    start = engine.pacu.position
                    move_player(grid)
                    legal = {c for _, c in grid.open_neighbors(start)}
                    legal.add(start)
                    self.assertIn(engine.pacu.position, legal)

                # Check every committed step, including accumulator catch-up.
                with patch.object(engine.pacu, 'update_position',
                                  side_effect=checked_move):
                    self.run_simulation(engine, rng)

    def run_simulation(self, engine: Engine, rng: random.Random) -> None:
        for tick in range(500):
            if engine.state != GameState.PLAYING:
                break
            if tick % 5 == 0:
                engine.set_direction(rng.choice(list(Direction)))
            before = engine.get_snapshot()
            engine.dt_update(rng.choice((0.01, 0.05, 0.1, 0.3)))
            after = engine.get_snapshot()
            self.assertIn(before.lives - after.lives, (0, 1))
            self.assertGreaterEqual(after.score, before.score)
            self.assertTrue(after.pacgums <= before.pacgums)
            self.assertTrue(after.supergums <= before.supergums)
            self.assertTrue(engine.grid.in_bounds(after.pacu_position))
            if (after.state == GameState.PLAYING
                    and after.lives == before.lives):
                for cell, _, state in after.ghosts:
                    self.assertTrue(engine.grid.in_bounds(cell))
                    if cell == after.pacu_position:
                        self.assertTrue(
                            state == GhostState.EATEN
                            or engine.invincible)


if __name__ == '__main__':
    unittest.main()
