"""Movement animation stays on committed steps when input changes."""
import unittest
from dataclasses import replace

from engine.creatures import Player
from engine.gameengine import Engine, PLAYER_INTERVAL, SPEED_FACTOR
from engine.grid import Grid
from engine.models import Cell, Direction, GameState
from shell.renderer import Renderer


class PlayerAnimationTests(unittest.TestCase):
    def setUp(self):
        self.grid = Grid(4, 4, [[0] * 4 for _ in range(4)])
        self.player = Player(Cell(1, 1))
        self.renderer = Renderer.__new__(Renderer)
        self.renderer.last_player_facing = Direction.EAST
        self.engine = Engine.__new__(Engine)
        self.engine.pacu = self.player
        self.engine.grid = self.grid
        self.engine.speed = False
        self.engine.freeze = False
        self.engine.invincible = False
        self.engine.player_accumulator = PLAYER_INTERVAL / 2
        self.engine.state = GameState.PLAYING
        self.engine.score = 0
        self.engine.lives = 3
        self.engine.level = 1
        self.engine.level_timer = 60
        self.engine.edible_timer = 0
        self.engine.ghosts = []
        self.engine.pacgums = set()
        self.engine.supergums = set()
        # No engine on the renderer: these helpers must use only snapshots.

    def visual_position(self):
        snapshot = self.engine.get_snapshot()
        self.renderer.get_player_facing(snapshot)
        return self.renderer.get_player_visual_position(snapshot)

    def test_quick_turn_does_not_redirect_current_animation(self):
        self.player.wanted_direction = Direction.EAST
        self.player.update_position(self.grid)
        self.assertEqual(self.visual_position(), (1, 1.5))
        self.player.wanted_direction = Direction.SOUTH
        self.assertEqual(self.visual_position(), (1, 1.5))
        self.assertEqual(self.renderer.last_player_facing, Direction.EAST)

        self.engine.player_accumulator = PLAYER_INTERVAL
        self.assertEqual(self.visual_position(), (1, 2))
        self.player.update_position(self.grid)
        self.engine.player_accumulator = 0
        self.assertEqual(self.visual_position(), (1, 2))
        self.assertEqual(self.renderer.last_player_facing, Direction.SOUTH)
        self.engine.player_accumulator = PLAYER_INTERVAL / 2
        self.assertEqual(self.visual_position(), (1.5, 2))

    def test_blocked_turn_preserves_actual_heading(self):
        self.player.position = Cell(3, 1)
        self.player.wanted_direction = Direction.EAST
        self.player.update_position(self.grid)
        self.player.wanted_direction = Direction.SOUTH
        self.player.update_position(self.grid)
        self.assertEqual(self.visual_position(), (3, 2.5))
        self.assertEqual(self.renderer.last_player_facing, Direction.EAST)
        self.player.update_position(self.grid)
        self.assertEqual(self.visual_position(), (3, 3))
        self.assertEqual(self.renderer.last_player_facing, Direction.EAST)

    def test_speed_and_reset(self):
        self.player.wanted_direction = Direction.EAST
        self.player.update_position(self.grid)
        self.engine.speed = True
        self.engine.player_accumulator = (
            PLAYER_INTERVAL * SPEED_FACTOR / 2
        )
        self.assertEqual(self.visual_position(), (1, 1.5))
        self.player.reset()
        self.assertEqual(self.visual_position(), (1, 1))

    def test_snapshot_is_stable_after_input_and_movement(self):
        self.player.wanted_direction = Direction.EAST
        self.player.update_position(self.grid)
        snapshot = self.engine.get_snapshot()
        self.player.wanted_direction = Direction.SOUTH
        self.player.update_position(self.grid)
        self.assertEqual(
            self.renderer.get_player_visual_position(snapshot), (1, 1.5),
        )
        self.assertEqual(self.renderer.get_player_facing(snapshot), Direction.EAST)

    def test_teleport_snaps_without_changing_facing(self):
        snapshot = replace(
            self.engine.get_snapshot(), pacu_previous_position=Cell(0, 0),
            pacu_position=Cell(3, 3), player_step_progress=0.5,
        )
        self.assertEqual(self.renderer.get_player_visual_position(snapshot), (3, 3))
        self.assertEqual(self.renderer.get_player_facing(snapshot), Direction.EAST)

    def test_progress_is_clamped(self):
        for elapsed, expected in ((-1, 0), (0, 0), (PLAYER_INTERVAL, 1), (10, 1)):
            with self.subTest(elapsed=elapsed):
                self.engine.player_accumulator = elapsed
                self.assertEqual(self.engine.get_snapshot().player_step_progress, expected)

    def test_stationary_player_keeps_last_facing(self):
        self.renderer.last_player_facing = Direction.SOUTH
        snapshot = self.engine.get_snapshot()
        self.assertEqual(self.renderer.get_player_facing(snapshot), Direction.SOUTH)


if __name__ == "__main__":
    unittest.main()
