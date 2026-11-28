"""Tests for Pac-Man engine gameplay rules."""

import unittest
from dataclasses import dataclass, field
from unittest.mock import patch

from engine.creatures import GhostState, Player
from engine.errors import GridError, InvalidInputError
from engine.gameengine import EDIBLE_DURATION, Engine
from engine.grid import Grid
from engine.models import Cell, Direction, GameState


@dataclass
class TestLevel:
    width: int = 5
    height: int = 5


@dataclass
class TestConfig:
    lives: int = 3
    levels: list[TestLevel] = field(
        default_factory=lambda: [TestLevel(), TestLevel()]
    )
    seed: int = 42
    level_timeout: float = 90.0
    points_per_pacgum: int = 10
    points_per_super_pacgum: int = 50
    points_per_ghost: int = 200


def open_grid(width: int = 5, height: int = 5) -> Grid:
    """Create a fully connected grid with no internal walls."""
    cells = [[0 for _ in range(width)] for _ in range(height)]
    return Grid(width, height, cells)


class EngineTestCase(unittest.TestCase):
    """Base fixture that replaces external maze generation."""

    def setUp(self) -> None:
        self.generated_seeds: list[int] = []
        generator_patch = patch(
            "engine.gameengine._generate_grid",
            side_effect=self.generate_grid,
        )
        generator_patch.start()
        self.addCleanup(generator_patch.stop)
        self.engine = self.create_engine()

    def generate_grid(self, width: int, height: int, seed: int) -> Grid:
        self.generated_seeds.append(seed)
        return open_grid(width, height)

    def create_engine(
        self,
        *,
        lives: int = 3,
        level_count: int = 2,
        level_timeout: float = 90.0,
    ) -> Engine:
        config = TestConfig(
            lives=lives,
            levels=[TestLevel() for _ in range(level_count)],
            level_timeout=level_timeout,
        )
        return Engine(config)


class EngineLevelTests(EngineTestCase):
    def test_first_level_uses_configured_seed(self) -> None:
        self.assertEqual(self.generated_seeds, [42])

    def test_later_level_uses_a_generated_seed(self) -> None:
        self.engine.pacgums.clear()
        self.engine.supergums.clear()
        self.assertTrue(self.engine._check_win())

        with patch.object(self.engine._rng, "randrange", return_value=1234):
            self.engine.continue_game()

        self.assertEqual(self.generated_seeds, [42, 1234])
        self.assertEqual(self.engine.level, 2)

    def test_player_starts_center_and_ghosts_start_at_corners(self) -> None:
        self.assertEqual(self.engine.pacu.position, Cell(2, 2))
        self.assertEqual(
            [ghost.position for ghost in self.engine.ghosts],
            self.engine.grid.get_corners(),
        )

    def test_pellets_cover_reachable_cells_except_start(self) -> None:
        corners = set(self.engine.grid.get_corners())
        pellets = self.engine.pacgums | self.engine.supergums

        self.assertEqual(len(self.engine.ghosts), 4)
        self.assertNotIn(self.engine.pacu.position, pellets)
        self.assertEqual(self.engine.supergums, corners)
        self.assertTrue(self.engine.pacgums.isdisjoint(corners))
        self.assertEqual(len(pellets), 24)

    def test_winning_level_keeps_score_and_lives_on_continue(self) -> None:
        self.engine.score = 123
        self.engine.lives = 2
        self.engine.pacgums.clear()
        self.engine.supergums.clear()
        self.engine._check_win()

        self.engine.continue_game()

        self.assertEqual(self.engine.score, 123)
        self.assertEqual(self.engine.lives, 2)
        self.assertEqual(self.engine.level, 2)
        self.assertEqual(self.engine.state, GameState.PLAYING)
        self.assertEqual(self.engine.level_timer, 90.0)

    def test_completing_final_level_wins_game(self) -> None:
        engine = self.create_engine(level_count=1)
        engine.pacgums.clear()
        engine.supergums.clear()

        self.assertTrue(engine._check_win())
        self.assertEqual(engine.state, GameState.GAME_WON)

    def test_engine_rejects_no_lives_or_no_levels(self) -> None:
        with self.assertRaises(ValueError):
            self.create_engine(lives=0)
        with self.assertRaises(ValueError):
            self.create_engine(level_count=0)


class EngineMovementTests(EngineTestCase):
    def test_player_moves_in_requested_direction(self) -> None:
        self.engine.freeze = True
        self.engine.set_direction(Direction.EAST)

        self.engine.dt_update(0.1)
        self.engine.dt_update(0.1)

        self.assertEqual(self.engine.pacu.position, Cell(2, 3))

    def test_player_cannot_move_through_a_wall(self) -> None:
        cells = [[0 for _ in range(5)] for _ in range(5)]
        cells[2][2] |= Direction.EAST
        cells[2][3] |= Direction.WEST
        grid = Grid(5, 5, cells)
        player = Player(Cell(2, 2))
        player.set_next_direction(Direction.EAST)

        player.update_position(grid)

        self.assertEqual(player.position, Cell(2, 2))

    def test_grid_blocks_moves_beyond_boundaries(self) -> None:
        grid = open_grid()

        self.assertFalse(grid.can_move(Cell(0, 0), Direction.NORTH))
        self.assertFalse(grid.can_move(Cell(4, 4), Direction.EAST))

    def test_grid_rejects_asymmetric_walls(self) -> None:
        cells = [[0 for _ in range(2)] for _ in range(2)]
        cells[0][0] = Direction.EAST

        with self.assertRaises(GridError):
            Grid(2, 2, cells)

    def test_player_speed_cheat_halves_step_interval(self) -> None:
        self.engine.freeze = True
        self.engine.toggle_speed()
        self.engine.set_direction(Direction.EAST)

        self.engine.dt_update(0.1)

        self.assertEqual(self.engine.pacu.position, Cell(2, 3))

    def test_invalid_direction_is_rejected(self) -> None:
        with self.assertRaises(InvalidInputError):
            self.engine.set_direction("east")  # type: ignore[arg-type]


class EngineScoringTests(EngineTestCase):
    def test_pacgum_increases_score_and_is_removed(self) -> None:
        target = Cell(2, 3)
        self.engine.pacgums = {target}
        self.engine.supergums.clear()
        self.engine.freeze = True
        self.engine.set_direction(Direction.EAST)

        self.engine.dt_update(0.1)
        self.engine.dt_update(0.1)

        self.assertEqual(self.engine.score, 10)
        self.assertNotIn(target, self.engine.pacgums)
        self.assertEqual(self.engine.state, GameState.LEVEL_WON)

    def test_final_pacgum_collision_loses_life_before_level_win(self) -> None:
        target = Cell(2, 3)
        ghost = self.engine.ghosts[0]
        ghost.position = target
        self.engine.pacgums = {target}
        self.engine.supergums.clear()
        self.engine.freeze = True
        self.engine.set_direction(Direction.EAST)

        self.engine.dt_update(0.1)
        self.engine.dt_update(0.1)

        self.assertEqual(self.engine.score, 10)
        self.assertEqual(self.engine.lives, 2)
        self.assertEqual(self.engine.state, GameState.LEVEL_WON)

    def test_game_over_takes_precedence_over_final_pacgum_win(self) -> None:
        target = Cell(2, 3)
        ghost = self.engine.ghosts[0]
        ghost.position = target
        self.engine.lives = 1
        self.engine.pacgums = {target}
        self.engine.supergums.clear()
        self.engine.freeze = True
        self.engine.set_direction(Direction.EAST)

        self.engine.dt_update(0.1)
        self.engine.dt_update(0.1)

        self.assertEqual(self.engine.score, 10)
        self.assertEqual(self.engine.lives, 0)
        self.assertEqual(self.engine.state, GameState.GAME_OVER)

    def test_super_pacgum_scores_and_frightens_ghosts(self) -> None:
        target = Cell(2, 3)
        self.engine.pacgums = {Cell(0, 1)}
        self.engine.supergums = {target}
        self.engine.freeze = True
        self.engine.set_direction(Direction.EAST)

        self.engine.dt_update(0.1)
        self.engine.dt_update(0.1)

        self.assertEqual(self.engine.score, 50)
        self.assertNotIn(target, self.engine.supergums)
        self.assertEqual(self.engine.edible_timer, EDIBLE_DURATION)
        self.assertTrue(
            all(
                ghost.state == GhostState.FRIGHTENED
                for ghost in self.engine.ghosts
            )
        )

    def test_eating_frightened_ghost_scores_and_starts_respawn(self) -> None:
        ghost = self.engine.ghosts[0]
        ghost.position = self.engine.pacu.position
        ghost.change_state(GhostState.FRIGHTENED)

        self.engine._handle_collisions()

        self.assertEqual(self.engine.score, 200)
        self.assertEqual(ghost.state, GhostState.EATEN)
        self.assertEqual(ghost.position, ghost.home_corner)
        self.assertEqual(ghost.respawn_timer, 5.0)

    def test_score_does_not_decrease_when_losing_a_life(self) -> None:
        self.engine.score = 350
        self.engine.ghosts[0].position = self.engine.pacu.position

        self.engine._handle_collisions()

        self.assertEqual(self.engine.score, 350)


class EngineGhostTests(EngineTestCase):
    def test_chasing_ghost_moves_toward_player(self) -> None:
        ghost = self.engine.ghosts[0]
        old_distance = (
            abs(ghost.position.row - 2) + abs(ghost.position.col - 2)
        )

        ghost.update_position(self.engine.grid, self.engine.pacu.position)

        new_distance = (
            abs(ghost.position.row - 2) + abs(ghost.position.col - 2)
        )
        self.assertEqual(new_distance, old_distance - 1)

    def test_frightened_ghost_moves_away_from_player(self) -> None:
        ghost = self.engine.ghosts[0]
        ghost.position = Cell(2, 1)
        ghost.current_direction = Direction.EAST
        ghost.change_state(GhostState.FRIGHTENED)

        ghost.update_position(self.engine.grid, Cell(2, 2))

        distance = (
            abs(ghost.position.row - 2) + abs(ghost.position.col - 2)
        )
        self.assertGreater(distance, 1)

    def test_eaten_ghost_respawns_as_normal_after_delay(self) -> None:
        ghost = self.engine.ghosts[0]
        ghost.ghost_die()

        ghost.tick_respawn(4.9, is_edible=False)
        self.assertEqual(ghost.state, GhostState.EATEN)

        ghost.tick_respawn(0.1, is_edible=False)
        self.assertEqual(ghost.state, GhostState.CHASE)
        self.assertEqual(ghost.position, ghost.home_corner)

    def test_eaten_ghost_respawns_frightened_if_powerup_remains(self) -> None:
        ghost = self.engine.ghosts[0]
        ghost.ghost_die()

        ghost.tick_respawn(5.0, is_edible=True)

        self.assertEqual(ghost.state, GhostState.FRIGHTENED)

    def test_chase_collision_loses_life_and_respawns_creatures(self) -> None:
        ghost = self.engine.ghosts[0]
        ghost.position = self.engine.pacu.position

        self.engine._handle_collisions()

        self.assertEqual(self.engine.lives, 2)
        self.assertEqual(self.engine.state, GameState.PLAYING)
        self.assertEqual(
            self.engine.pacu.position, self.engine.pacu.start_cell
        )
        self.assertEqual(
            [item.position for item in self.engine.ghosts],
            self.engine.grid.get_corners(),
        )

    def test_last_life_collision_ends_game(self) -> None:
        self.engine.lives = 1
        self.engine.ghosts[0].position = self.engine.pacu.position

        self.engine._handle_collisions()

        self.assertEqual(self.engine.lives, 0)
        self.assertEqual(self.engine.state, GameState.GAME_OVER)

    def test_invincibility_prevents_life_loss(self) -> None:
        self.engine.invincible = True
        self.engine.ghosts[0].position = self.engine.pacu.position

        self.engine._handle_collisions()

        self.assertEqual(self.engine.lives, 3)
        self.assertEqual(self.engine.state, GameState.PLAYING)

    def test_freeze_cheat_stops_ghost_movement(self) -> None:
        self.engine.freeze = True
        start_positions = [ghost.position for ghost in self.engine.ghosts]

        self.engine.dt_update(0.1)
        self.engine.dt_update(0.1)

        self.assertEqual(
            [ghost.position for ghost in self.engine.ghosts],
            start_positions,
        )


class EngineTimerAndCheatTests(EngineTestCase):
    def test_timeout_loses_life_and_resets_timer(self) -> None:
        engine = self.create_engine(level_timeout=0.05)
        engine.freeze = True

        engine.dt_update(0.1)

        self.assertEqual(engine.lives, 2)
        self.assertEqual(engine.level_timer, 0.05)

    def test_paused_game_does_not_advance(self) -> None:
        initial_timer = self.engine.level_timer
        self.engine.pause_game()

        self.engine.dt_update(0.1)

        self.assertEqual(self.engine.state, GameState.PAUSED)
        self.assertEqual(self.engine.level_timer, initial_timer)

    def test_resume_restarts_play(self) -> None:
        self.engine.pause_game()

        self.engine.resume_game()

        self.assertEqual(self.engine.state, GameState.PLAYING)

    def test_extra_life_is_capped(self) -> None:
        self.engine.lives = 8
        self.engine.add_extra_life()
        self.engine.add_extra_life()

        self.assertEqual(self.engine.lives, 9)

    def test_skip_level_clears_collectibles_and_completes_level(self) -> None:
        self.engine.skip_level()

        self.assertFalse(self.engine.pacgums)
        self.assertFalse(self.engine.supergums)
        self.assertEqual(self.engine.state, GameState.LEVEL_WON)

    def test_reset_cheats_clears_flags_and_extra_lives(self) -> None:
        self.engine.invincible = True
        self.engine.freeze = True
        self.engine.speed = True
        self.engine.lives = 7

        self.engine.reset_cheats()

        self.assertFalse(self.engine.invincible)
        self.assertFalse(self.engine.freeze)
        self.assertFalse(self.engine.speed)
        self.assertEqual(self.engine.lives, 3)

    def test_snapshot_contains_game_state_and_cheats(self) -> None:
        self.engine.invincible = True
        self.engine.freeze = True
        self.engine.speed = True

        snapshot = self.engine.get_snapshot()

        self.assertEqual(snapshot.state, GameState.PLAYING)
        self.assertEqual(snapshot.pacu_position, self.engine.pacu.position)
        self.assertEqual(snapshot.pacgums, frozenset(self.engine.pacgums))
        self.assertTrue(snapshot.invincible)
        self.assertTrue(snapshot.freeze)
        self.assertTrue(snapshot.speed)


if __name__ == "__main__":
    unittest.main()
