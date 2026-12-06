"""Engine lifecycle, timing, scoring, input and snapshot contracts."""

import itertools
import math
import unittest
from dataclasses import FrozenInstanceError
from unittest.mock import patch

from engine.creatures import GhostState
from engine.errors import (
    EngineConfigError, GridError, InvalidInputError, MazeAdapterError,
)
from engine.gameengine import EDIBLE_DURATION, Engine, MAX_LIVES
from engine.grid import Grid
from engine.models import Cell, Direction, GameState
from shell.config import LevelConfig
from tests.support import TestConfig, make_ghost


def make_engine(levels: int = 1) -> Engine:
    grid = Grid(5, 3, [[0] * 5 for _ in range(3)])
    config = TestConfig(levels=[LevelConfig(5, 3)] * levels)
    with patch('engine.gameengine._generate_grid', return_value=grid):
        engine = Engine(config)
    engine.ghosts = []
    return engine


class LifecycleTests(unittest.TestCase):
    def test_invalid_initial_configuration(self) -> None:
        for config in (TestConfig(lives=0), TestConfig(lives=-1),
                       TestConfig(levels=[])):
            with self.subTest(config=config), self.assertRaises(
                    EngineConfigError):
                Engine(config)

    def test_initial_level_placement(self) -> None:
        grid = Grid(5, 3, [[0] * 5 for _ in range(3)])
        with patch('engine.gameengine._generate_grid',
                   return_value=grid) as gen:
            e = Engine(TestConfig())
        gen.assert_called_once_with(5, 3, 42)
        self.assertEqual(e.pacu.position, Cell(1, 2))
        self.assertEqual([g.position for g in e.ghosts], grid.get_corners())
        self.assertEqual(e.supergums, set(grid.get_corners()))
        self.assertFalse(e.pacgums & e.supergums)
        self.assertEqual(e.pacgums | e.supergums,
                         set(grid.get_all_cells()) - {e.pacu.position})
        self.assertEqual((e.score, e.lives, e.level), (0, 3, 1))
        self.assertEqual(e.state, GameState.PLAYING)

    def test_spawn_fallback_and_unreachable_pellets(self) -> None:
        # The centre is sealed; only the top row is reachable.
        grid = Grid(3, 3, [[13, 5, 7], [15] * 3, [15] * 3])
        with patch('engine.gameengine._generate_grid', return_value=grid):
            e = Engine(TestConfig())
        self.assertEqual(e.pacu.position, Cell(0, 1))
        self.assertEqual(e.pacgums | e.supergums, {Cell(0, 0), Cell(0, 2)})

    def test_completely_closed_maze_rejected(self) -> None:
        with patch('engine.gameengine._generate_grid',
                   return_value=Grid(1, 1, [[15]])):
            with self.assertRaises(GridError):
                Engine(TestConfig())

    def test_generation_error_propagates(self) -> None:
        with patch('engine.gameengine._generate_grid',
                   side_effect=MazeAdapterError('broken maze')):
            with self.assertRaises(MazeAdapterError):
                Engine(TestConfig())

    def test_level_transition_preserves_progress_resets_timers(self) -> None:
        e = make_engine(2)
        e.score, e.lives = 123, 2
        e.edible_timer = 2
        e.player_accumulator = e.ghost_accumulator = 0.1
        e.level_timer = 4
        e.speed = e.freeze = e.invincible = True
        e.skip_level()
        self.assertEqual(e.state, GameState.LEVEL_WON)
        with patch('engine.gameengine._generate_grid',
                   return_value=e.grid) as gen:
            e.continue_game()
        self.assertEqual(gen.call_args.args[:2], (5, 3))
        self.assertTrue(0 <= gen.call_args.args[2] < 2**32)
        self.assertEqual((e.level, e.lives, e.score), (2, 2, 123))
        self.assertEqual(e.state, GameState.PLAYING)
        self.assertEqual((e.edible_timer, e.player_accumulator,
                          e.ghost_accumulator), (0, 0, 0))
        self.assertEqual(e.level_timer, e.config.level_timeout)
        self.assertTrue(e.speed and e.freeze and e.invincible)
        self.assertTrue(e.pacgums and e.supergums)
        self.assertEqual(len(e.ghosts), 4)
        e.skip_level()
        self.assertEqual(e.state, GameState.GAME_WON)
        e.continue_game()
        self.assertEqual(e.level, 2)

    def test_continue_ignored_outside_level_won(self) -> None:
        for state in GameState:
            if state == GameState.LEVEL_WON:
                continue
            e = make_engine(2)
            e.state = state
            before = e.get_snapshot()
            e.continue_game()
            self.assertEqual(e.get_snapshot(), before)

    def test_pause_resume_state_matrix(self) -> None:
        for state in GameState:
            for action in ('pause_game', 'resume_game'):
                with self.subTest(state=state, action=action):
                    e = make_engine()
                    e.state = state
                    getattr(e, action)()
                    expected = state
                    if action == 'pause_game' and state == GameState.PLAYING:
                        expected = GameState.PAUSED
                    if action == 'resume_game' and state == GameState.PAUSED:
                        expected = GameState.PLAYING
                    self.assertEqual(e.state, expected)

    def test_pause_freezes_respawn_and_timers(self) -> None:
        e = make_engine()
        ghost = make_ghost(Cell(0, 0), GhostState.EATEN)
        ghost.respawn_timer = 1
        e.ghosts = [ghost]
        e.edible_timer = 2
        e.pause_game()
        before = e.get_snapshot()
        e.dt_update(0.1)
        self.assertEqual(e.get_snapshot(), before)
        self.assertEqual(ghost.respawn_timer, 1)
        e.resume_game()
        e.dt_update(0.1)
        self.assertAlmostEqual(ghost.respawn_timer, 0.9)


class TimingAndScoringTests(unittest.TestCase):
    def test_player_step_thresholds_and_speed(self) -> None:
        for speed, steps in ((False, 2), (True, 1)):
            e = make_engine()
            e.speed = speed
            e.set_direction(Direction.EAST)
            for _ in range(steps - 1):
                e.dt_update(0.1)
                self.assertEqual(e.pacu.position, Cell(1, 2))
            e.dt_update(0.1)
            self.assertEqual(e.pacu.position, Cell(1, 3))
            self.assertEqual(e.score, 10)
            self.assertAlmostEqual(e.player_accumulator, 0)

    def test_large_dt_matches_clamped_dt(self) -> None:
        a, b = make_engine(), make_engine()
        for e in (a, b):
            e.set_direction(Direction.EAST)
        a.dt_update(1000)
        b.dt_update(0.1)
        self.assertEqual(a.get_snapshot(), b.get_snapshot())

    def test_nonfinite_dt_rejected_without_mutation(self) -> None:
        for dt in (math.nan, math.inf, -math.inf):
            with self.subTest(dt=dt):
                e = make_engine()
                before = e.get_snapshot()
                with self.assertRaises(InvalidInputError):
                    e.dt_update(dt)
                self.assertEqual(e.get_snapshot(), before)

    def test_ghost_step_threshold(self) -> None:
        e = make_engine()
        ghost = make_ghost(Cell(0, 0))
        e.ghosts = [ghost]
        with patch.object(ghost, 'update_position') as move:
            for _ in range(3):
                e.dt_update(0.1)
            move.assert_not_called()
            e.dt_update(0.05)
            move.assert_called_once()

    def test_pickup_preserves_ghost_step_fraction(self) -> None:
        e = make_engine()
        e.freeze = True
        e.supergums = {Cell(1, 3)}
        e.ghost_accumulator = e.get_ghost_interval() / 2
        e.set_direction(Direction.EAST)
        e.player_accumulator = 0.1
        e.dt_update(0.1)
        self.assertEqual(e.edible_timer, EDIBLE_DURATION)
        self.assertAlmostEqual(e.get_ghost_step_progress(), 0.5)
        e.edible_timer = 0.1
        e.dt_update(0.1)
        self.assertAlmostEqual(e.get_ghost_step_progress(), 0.5)

    def test_freeze_only_stops_ghost_movement(self) -> None:
        e = make_engine()
        e.freeze = True
        ghost = make_ghost(Cell(0, 0), GhostState.FRIGHTENED)
        e.ghosts = [ghost]
        e.edible_timer = 0.05
        e.ghost_accumulator = 1
        with patch.object(ghost, 'update_position') as move:
            e.dt_update(0.1)
            move.assert_not_called()
        self.assertEqual(ghost.state, GhostState.CHASE)
        self.assertAlmostEqual(e.level_timer, 89.9)

    def test_timeout_resets_or_ends_game(self) -> None:
        for lives in (1, 2):
            e = make_engine()
            e.lives = lives
            e.level_timer = 0.05
            e.dt_update(0.1)
            self.assertEqual(e.lives, lives - 1)
            self.assertEqual(e.state, GameState.GAME_OVER if lives == 1
                             else GameState.PLAYING)
            self.assertIsNotNone(e.death_snapshot)

    def test_final_pickup_beats_timeout(self) -> None:
        for supergum, levels in itertools.product((False, True), (1, 2)):
            e = make_engine(levels)
            target = Cell(1, 3)
            e.pacgums = set() if supergum else {target}
            e.supergums = {target} if supergum else set()
            e.set_direction(Direction.EAST)
            e.player_accumulator = 0.1
            e.level_timer = 0.01
            e.dt_update(0.1)
            self.assertEqual(e.state, GameState.GAME_WON if levels == 1
                             else GameState.LEVEL_WON)
            self.assertEqual(e.lives, 3)
            self.assertEqual(e.score, 50 if supergum else 10)

    def test_collision_stops_entire_tick_after_reset(self) -> None:
        e = make_engine()
        e.ghosts = [make_ghost(Cell(1, 3))]
        e.set_direction(Direction.EAST)
        e.player_accumulator = 1
        e.ghost_accumulator = 1
        with patch.object(e, '_move_ghosts') as move:
            e.dt_update(0.1)
            move.assert_not_called()
        self.assertEqual(e.lives, 2)
        self.assertEqual((e.player_accumulator, e.ghost_accumulator), (0, 0))
        self.assertEqual(e.level_timer, e.config.level_timeout)

    def test_revisiting_pickup_does_not_score_again(self) -> None:
        e = make_engine()
        e.supergums.clear()
        e.set_direction(Direction.EAST)
        e._move_player()
        self.assertEqual(e.score, 10)
        e.set_direction(Direction.WEST)
        e._move_player()
        e.set_direction(Direction.EAST)
        e._move_player()
        self.assertEqual(e.score, 10)

    def test_invincible_can_collect_occupied_supergum(self) -> None:
        e = make_engine()
        e.invincible = True
        e.supergums = {Cell(1, 3)}
        e.ghosts = [make_ghost(Cell(1, 3))]
        e.set_direction(Direction.EAST)
        e._move_player()
        self.assertEqual(e.lives, 3)
        self.assertNotIn(Cell(1, 3), e.supergums)
        # Once made edible, an overlapping ghost is resolved immediately.
        self.assertEqual(e.ghosts[0].state, GhostState.EATEN)
        self.assertEqual(e.score, 260)


class InputCheatSnapshotTests(unittest.TestCase):
    def test_direction_inputs(self) -> None:
        e = make_engine()
        for direction in Direction:
            e.set_direction(direction)
            self.assertEqual(e.pacu.wanted_direction, direction)
            e.set_direction(None)
            self.assertEqual(e.pacu.wanted_direction, direction)
        for invalid in (1, 'EAST', [], object()):
            with self.subTest(invalid=invalid):
                with self.assertRaises(InvalidInputError):
                    e.set_direction(invalid)  # type: ignore[arg-type]
        for state in GameState:
            if state != GameState.PLAYING:
                e.state = state
                e.pacu.wanted_direction = None
                e.set_direction(Direction.NORTH)
                self.assertIsNone(e.pacu.wanted_direction)

    def test_cheats_toggle_and_reset(self) -> None:
        e = make_engine()
        for name in ('speed', 'freeze', 'invincible'):
            toggle = getattr(e, 'toggle_' + name)
            toggle()
            self.assertTrue(getattr(e, name))
            toggle()
            self.assertFalse(getattr(e, name))
            toggle()
        e.lives = MAX_LIVES
        e.reset_cheats()
        self.assertEqual(e.lives, 3)
        self.assertFalse(e.speed or e.freeze or e.invincible)
        e.lives = 1
        e.reset_cheats()
        self.assertEqual(e.lives, 1)

    def test_extra_lives_capped(self) -> None:
        e = make_engine()
        for _ in range(20):
            e.add_extra_life()
        self.assertEqual(e.lives, MAX_LIVES)

    def test_gameplay_only_cheats_ignored_when_inactive(self) -> None:
        for state in GameState:
            if state == GameState.PLAYING:
                continue
            e = make_engine()
            e.state = state
            e.speed = e.freeze = e.invincible = True
            before = e.get_snapshot()
            e.add_extra_life()
            e.reset_cheats()
            e.skip_level()
            self.assertEqual(e.get_snapshot(), before)

    def test_interpolation_clamped_for_all_speeds(self) -> None:
        for speed, edible, accumulator in itertools.product(
                (False, True), (0, 2), (-1, 0, 0.05, 1)):
            e = make_engine()
            e.speed, e.edible_timer = speed, edible
            e.player_accumulator = e.ghost_accumulator = accumulator
            player_interval = 0.1 if speed else 0.2
            self.assertEqual(e.get_player_step_progress(),
                             max(0, min(1, accumulator / player_interval)))
            self.assertEqual(e.get_ghost_step_progress(), max(
                0, min(1, accumulator / e.get_ghost_interval())))

    def test_snapshot_is_detached_from_engine(self) -> None:
        e = make_engine()
        ghost = make_ghost(Cell(0, 0))
        e.ghosts = [ghost]
        snapshot = e.get_snapshot()
        e.pacgums.clear()
        e.supergums.clear()
        ghost.position = Cell(0, 1)
        e.score = 999
        self.assertTrue(snapshot.pacgums and snapshot.supergums)
        self.assertEqual(snapshot.ghosts[0][0], Cell(0, 0))
        self.assertEqual(snapshot.score, 0)
        snapshot.ghosts.clear()
        self.assertEqual(len(e.ghosts), 1)
        with self.assertRaises(FrozenInstanceError):
            snapshot.score = 5  # type: ignore[misc]

    def test_death_snapshot_captures_collision_before_reset(self) -> None:
        e = make_engine()
        target = Cell(1, 3)
        e.ghosts = [make_ghost(target)]
        e.set_direction(Direction.EAST)
        e._move_player()
        snapshot = e.death_snapshot
        assert snapshot is not None
        self.assertEqual(snapshot.pacu_position, target)
        self.assertEqual(snapshot.lives, 3)
        self.assertEqual(snapshot.score, 0)
        self.assertIn(target, snapshot.pacgums)
        self.assertEqual(e.pacu.position, e.pacu.start_cell)
