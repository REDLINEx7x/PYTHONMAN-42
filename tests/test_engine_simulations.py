"""Reproducible action sequences and complete real-maze playthroughs."""

import itertools
import math
import random
import unittest

from engine.bfs import path_finding
from engine.creatures import GhostState
from engine.gameengine import Engine
from engine.models import Direction, GameState
from shell.config import LevelConfig
from tests.support import TestConfig


class EngineSimulationTests(unittest.TestCase):
    def test_randomized_actions_preserve_engine_invariants(self) -> None:
        for seed in range(64):
            with self.subTest(seed=seed):
                self.run_actions(seed)

    def run_actions(self, seed: int) -> None:
        rng = random.Random(seed)
        e = Engine(TestConfig(seed=seed, lives=9,
                              levels=[LevelConfig(15, 11)] * 3))
        e._ghost_rng.seed(seed)
        for tick in range(1000):
            if e.state in (GameState.GAME_OVER, GameState.GAME_WON):
                break
            if e.state == GameState.LEVEL_WON:
                e.continue_game()
                continue
            action = rng.randrange(30)
            if action < 4:
                e.set_direction(list(Direction)[action])
            elif action == 4:
                e.toggle_invincible()
            elif action == 5:
                e.toggle_freeze()
            elif action == 6:
                e.toggle_speed()
            elif action == 7:
                e.add_extra_life()
            elif action == 8:
                e.pause_game()
            elif action == 9:
                e.resume_game()
            elif action == 10:
                e.reset_cheats()
            elif action == 11 and tick > 300:
                e.skip_level()
            before = e.get_snapshot()
            dt = rng.choice((-1, 0, 0.001, 0.05, 0.1, 1))
            e.dt_update(dt)
            after = e.get_snapshot()
            context = f'seed={seed}, tick={tick}, action={action}'
            with self.subTest(context=context):
                if before.state != GameState.PLAYING or dt <= 0:
                    self.assertEqual(after, before)
                self.assertIn(before.lives - after.lives, (0, 1))
                self.assertGreaterEqual(after.score, before.score)
                self.assertTrue(after.pacgums <= before.pacgums)
                self.assertTrue(after.supergums <= before.supergums)
                self.assertFalse(after.pacgums & after.supergums)
                self.assertTrue(e.grid.in_bounds(after.pacu_position))
                self.assertTrue(math.isfinite(e.level_timer))
                self.assertTrue(math.isfinite(e.edible_timer))
                self.assertGreaterEqual(e.level_timer, 0)
                self.assertGreaterEqual(e.edible_timer, 0)
                self.assertTrue(0 <= after.player_step_progress <= 1)
                self.assertTrue(0 <= after.ghost_step_progress <= 1)
                for cell, previous, state in after.ghosts:
                    self.assertTrue(e.grid.in_bounds(cell))
                    self.assertTrue(e.grid.in_bounds(previous))
                    if (dt > 0 and after.state == GameState.PLAYING
                            and after.lives == before.lives
                            and cell == after.pacu_position):
                        self.assertTrue(state == GhostState.EATEN
                                        or e.invincible)

    def test_collect_every_pellet_through_multiple_real_levels(self) -> None:
        # Navigate real generated mazes through public input/tick APIs.
        # Frozen ghosts still exercise collisions; invincibility allows a
        # deterministic complete playthrough independent of AI decisions.
        for seed, speed in itertools.product((1, 42, 123), (False, True)):
            with self.subTest(seed=seed, speed=speed):
                e = Engine(TestConfig(
                    seed=seed, level_timeout=10000,
                    levels=[LevelConfig(15, 11), LevelConfig(17, 13)]))
                e._ghost_rng.seed(seed)
                e.invincible = e.freeze = True
                e.speed = speed
                pellet_score = 0
                for level in (1, 2):
                    self.assertEqual(e.level, level)
                    pellet_score += (len(e.pacgums) * 10
                                     + len(e.supergums) * 50)
                    steps = 0
                    while e.state == GameState.PLAYING:
                        remaining = e.pacgums | e.supergums
                        self.assertTrue(remaining)
                        target = min(remaining)
                        path = path_finding(e.grid, e.pacu.position, target)
                        self.assertTrue(path)
                        for direction in path:
                            if e.state != GameState.PLAYING:
                                break
                            start = e.pacu.position
                            e.set_direction(direction)
                            for _ in range(1 if speed else 2):
                                e.dt_update(0.1)
                            self.assertEqual(e.pacu.position,
                                             e.grid.neighbor(start, direction))
                            steps += 1
                            self.assertLess(steps, 10000)
                    self.assertFalse(e.pacgums or e.supergums)
                    self.assertEqual(e.lives, 3)
                    self.assertEqual(e.state, GameState.LEVEL_WON if level == 1
                                     else GameState.GAME_WON)
                    self.assertGreaterEqual(e.score, pellet_score)
                    self.assertEqual((e.score - pellet_score) % 200, 0)
                    e.continue_game()
