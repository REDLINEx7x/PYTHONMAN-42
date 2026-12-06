"""Maze validation, independent path oracle, AI and difficulty tests."""

import itertools
import random
import unittest
from dataclasses import FrozenInstanceError
from types import SimpleNamespace
from unittest.mock import patch

from engine.adapter import _generate_grid
from engine.bfs import path_finding
from engine.creatures import Ghost, GhostState, Player, RESPAWN_DELAY
from engine.difficulty import (
    EASIEST_ACCURACY, EASIEST_GHOST_STEP_TIME, GHOST_STEP_FLOOR,
    HARDEST_ACCURACY, HARDEST_GHOST_STEP_TIME, compute_difficulty_profile,
)
from engine.errors import GridError, MazeAdapterError
from engine.grid import Grid
from engine.models import Cell, Direction
from tests.support import make_ghost, small_grid


class GridAndPathTests(unittest.TestCase):
    def test_invalid_dimensions_shapes_and_masks(self) -> None:
        cases: list[tuple[int, int, list[list[int]]]] = [
                 (0, 1, [[]]), (1, 0, []), (-1, 1, [[]]),
                 (1, -1, []), (2, 2, [[0, 0]]),
                 (2, 1, [[0]]), (1, 1, [[-1]]), (1, 1, [[16]])]
        for width, height, cells in cases:
            with self.subTest(case=(width, height, cells)):
                with self.assertRaises(GridError):
                    Grid(width, height, cells)

    def test_input_cells_copied(self) -> None:
        cells = [[13, 7]]
        grid = Grid(2, 1, cells)
        cells[0][0] = 15
        cells.append([15, 15])
        self.assertEqual(grid.walls_here(Cell(0, 0)), 13)
        self.assertEqual(grid.get_height(), 1)
        self.assertEqual(grid.get_width(), 2)
        self.assertTrue(grid.can_move(Cell(0, 0), Direction.EAST))

    def test_invalid_wall_lookup(self) -> None:
        grid = Grid(1, 1, [[15]])
        for cell in (Cell(-1, 0), Cell(0, -1), Cell(1, 0), Cell(0, 1)):
            with self.subTest(cell=cell), self.assertRaises(GridError):
                grid.walls_here(cell)

    def test_direction_algebra(self) -> None:
        self.assertEqual({int(d) for d in Direction}, {1, 2, 4, 8})
        for direction in Direction:
            self.assertEqual(direction.opposite.opposite, direction)
            self.assertEqual(direction.row_step,
                             -direction.opposite.row_step)
            self.assertEqual(direction.col_step,
                             -direction.opposite.col_step)
            self.assertEqual(abs(direction.row_step)
                             + abs(direction.col_step), 1)

    def test_small_maze_shortest_paths_against_distance_oracle(self) -> None:
        # Floyd-Warshall uses a different algorithm from the engine's BFS.
        for edges in range(16):
            grid = small_grid(edges)
            cells = grid.get_all_cells()
            distances = {(a, b): (0 if a == b else 99)
                         for a in cells for b in cells}
            for a in cells:
                for _, b in grid.open_neighbors(a):
                    distances[a, b] = 1
            for k, a, b in itertools.product(cells, repeat=3):
                distances[a, b] = min(distances[a, b],
                                      distances[a, k] + distances[k, b])
            for a, b in itertools.product(cells, repeat=2):
                with self.subTest(edges=edges, start=a, target=b):
                    path = path_finding(grid, a, b)
                    expected = distances[a, b]
                    self.assertEqual(len(path), 0 if expected == 99
                                     else expected)
                    cursor = a
                    for direction in path:
                        self.assertTrue(grid.can_move(cursor, direction))
                        cursor = grid.neighbor(cursor, direction)
                    if expected != 99:
                        self.assertEqual(cursor, b)

    def test_out_of_bounds_path_is_empty(self) -> None:
        grid = small_grid(15)
        for invalid in (Cell(-1, 0), Cell(2, 0)):
            self.assertEqual(path_finding(grid, invalid, Cell(0, 0)), [])
            self.assertEqual(path_finding(grid, Cell(0, 0), invalid), [])

    def test_long_corridor_path(self) -> None:
        grid = Grid(1000, 1, [[13] + [5] * 998 + [7]])
        path = path_finding(grid, Cell(0, 0), Cell(0, 999))
        self.assertEqual(path, [Direction.EAST] * 999)


class CreatureTests(unittest.TestCase):
    def test_player_buffered_turn_and_reset(self) -> None:
        player = Player(Cell(0, 0))
        player.set_next_direction(Direction.EAST)
        player.set_next_direction(None)
        player.update_position(Grid(2, 1, [[13, 7]]))
        self.assertEqual(player.position, Cell(0, 1))
        self.assertEqual(player.previous_position, Cell(0, 0))
        player.reset()
        self.assertEqual(player.position, Cell(0, 0))
        self.assertEqual(player.previous_position, player.position)
        self.assertIsNone(player.current_direction)
        self.assertIsNone(player.wanted_direction)

    def test_accurate_ghost_follows_shortest_path(self) -> None:
        grid = Grid(5, 1, [[13, 5, 5, 5, 7]])
        ghost = make_ghost(Cell(0, 4))
        for col in range(3, -1, -1):
            ghost.update_position(grid, Cell(0, 0))
            self.assertEqual(ghost.position, Cell(0, col))
            self.assertEqual(ghost.previous_position, Cell(0, col + 1))

    def test_frightened_ghost_chooses_greatest_distance(self) -> None:
        grid = Grid(5, 1, [[13, 5, 5, 5, 7]])
        ghost = make_ghost(Cell(0, 2), GhostState.FRIGHTENED)
        ghost.current_direction = Direction.WEST
        ghost.update_position(grid, Cell(0, 0))
        self.assertEqual(ghost.position, Cell(0, 3))

    def test_frightened_ties_prefer_not_reversing(self) -> None:
        ghost = make_ghost(Cell(1, 1), GhostState.FRIGHTENED)
        ghost.current_direction = Direction.EAST
        grid = Grid(3, 3, [[0] * 3 for _ in range(3)])
        for _ in range(30):
            ghost.position = Cell(1, 1)
            ghost.current_direction = Direction.EAST
            ghost.run_away(grid, Cell(1, 1))
            self.assertNotEqual(ghost.position, Cell(1, 0))

    def test_wandering_avoids_reverse_except_at_dead_end(self) -> None:
        grid = Grid(3, 1, [[13, 5, 7]])
        for ignore in (False, True):
            ghost = make_ghost(Cell(0, 1))
            ghost.accuracy = 0
            ghost.current_direction = Direction.EAST
            ghost.update_position(grid, Cell(0, 0), ignore_pacu=ignore)
            self.assertEqual(ghost.position, Cell(0, 2))
            ghost.update_position(grid, Cell(0, 0), ignore_pacu=ignore)
            self.assertEqual(ghost.position, Cell(0, 1))

    def test_isolated_ghosts_stay_put(self) -> None:
        grid = Grid(2, 1, [[15, 15]])
        for state, ignore in itertools.product(GhostState, (False, True)):
            ghost = make_ghost(Cell(0, 0), state)
            ghost.update_position(grid, Cell(0, 1), ignore_pacu=ignore)
            self.assertEqual(ghost.position, Cell(0, 0))

    def test_respawn_boundaries_and_edibility(self) -> None:
        for edible, dt in itertools.product((False, True), (0.5, 1, 2)):
            ghost = Ghost(Cell(0, 0), Cell(0, 4), random.Random(1), 1)
            ghost.ghost_die()
            self.assertEqual(ghost.respawn_timer, RESPAWN_DELAY)
            ghost.respawn_timer = 1
            ghost.tick_respawn(dt, edible)
            if dt < 1:
                self.assertEqual(ghost.state, GhostState.EATEN)
                self.assertEqual(ghost.respawn_timer, 0.5)
                self.assertEqual(ghost.position, Cell(0, 0))
            else:
                self.assertEqual(ghost.respawn_timer, 0)
                self.assertEqual(ghost.position, Cell(0, 4))
                self.assertEqual(ghost.previous_position, ghost.position)
                self.assertEqual(ghost.state, GhostState.FRIGHTENED if edible
                                 else GhostState.CHASE)

    def test_respawn_tick_ignores_living_ghosts(self) -> None:
        for state in (GhostState.CHASE, GhostState.FRIGHTENED):
            ghost = make_ghost(Cell(0, 0), state)
            ghost.tick_respawn(10, True)
            self.assertEqual(ghost.state, state)
            self.assertEqual(ghost.position, Cell(0, 0))

    def test_reset_returns_to_home(self) -> None:
        ghost = Ghost(Cell(0, 0), Cell(0, 4), random.Random(1), 1)
        ghost.ghost_die()
        ghost.reset()
        self.assertEqual(ghost.position, Cell(0, 4))
        self.assertEqual(ghost.previous_position, ghost.position)
        self.assertEqual(ghost.state, GhostState.CHASE)
        self.assertEqual(ghost.respawn_timer, 0)


class DifficultyTests(unittest.TestCase):
    def test_endpoints_and_clamping(self) -> None:
        easy = compute_difficulty_profile(0, 10)
        hard = compute_difficulty_profile(9, 10)
        self.assertAlmostEqual(easy.accuracy, EASIEST_ACCURACY)
        self.assertAlmostEqual(easy.ghost_step_time, EASIEST_GHOST_STEP_TIME)
        self.assertEqual(easy.hunters, 1)
        self.assertAlmostEqual(hard.accuracy, HARDEST_ACCURACY)
        self.assertAlmostEqual(hard.ghost_step_time, HARDEST_GHOST_STEP_TIME)
        self.assertEqual(hard.hunters, 4)
        self.assertEqual(compute_difficulty_profile(-100, 10), easy)
        self.assertEqual(compute_difficulty_profile(100, 10), hard)
        for total in (-1, 0, 1):
            self.assertEqual(compute_difficulty_profile(99, total), easy)
        with self.assertRaises(FrozenInstanceError):
            easy.hunters = 4  # type: ignore[misc]

    def test_monotonic_bounded_progression(self) -> None:
        for total in (2, 3, 10, 100):
            profiles = [compute_difficulty_profile(i, total)
                        for i in range(total)]
            for a, b in zip(profiles, profiles[1:]):
                self.assertLessEqual(a.accuracy, b.accuracy)
                self.assertGreaterEqual(a.ghost_step_time, b.ghost_step_time)
                self.assertLessEqual(a.hunters, b.hunters)
            for p in profiles:
                self.assertTrue(0 <= p.accuracy <= 1)
                self.assertGreaterEqual(p.ghost_step_time, GHOST_STEP_FLOOR)
                self.assertTrue(1 <= p.hunters <= 4)


class AdapterTests(unittest.TestCase):
    def test_generator_arguments_and_conversion(self) -> None:
        maze = SimpleNamespace(maze=((13, 7),))
        with patch('engine.adapter.MazeGenerator', return_value=maze) as gen:
            grid = _generate_grid(2, 1, 123)
        gen.assert_called_once_with(size=(2, 1), entry_cell=(0, 0),
                                    exit_cell=(1, 0), perfect=False, seed=123)
        self.assertEqual(grid.walls_here(Cell(0, 0)), 13)

    def test_generator_failure_preserves_cause(self) -> None:
        cause = RuntimeError('generator failed')
        with patch('engine.adapter.MazeGenerator', side_effect=cause):
            with self.assertRaises(MazeAdapterError) as error:
                _generate_grid(4, 4, 42)
        self.assertIs(error.exception.__cause__, cause)
        self.assertIn('4x4, seed=42', str(error.exception))

    def test_invalid_generator_output_wrapped(self) -> None:
        for maze in ([], [[16]], [[0, 0]], [[None]]):
            with self.subTest(maze=maze):
                with patch('engine.adapter.MazeGenerator',
                           return_value=SimpleNamespace(maze=maze)):
                    with self.assertRaises(MazeAdapterError):
                        _generate_grid(1, 1, 42)

    def test_real_generator_repeatable_for_seed(self) -> None:
        for width, height in ((4, 4), (15, 11), (25, 21)):
            for seed in (1, 42, 2**32 - 1):
                with self.subTest(size=(width, height), seed=seed):
                    a = _generate_grid(width, height, seed)
                    b = _generate_grid(width, height, seed)
                    self.assertEqual(a.get_all_cells(), b.get_all_cells())
                    self.assertEqual([a.walls_here(c)
                                      for c in a.get_all_cells()],
                                     [b.walls_here(c)
                                      for c in b.get_all_cells()])
