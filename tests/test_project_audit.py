"""Whole-project audit: persistence, resources, rendering and UI flows."""

import contextlib
from dataclasses import replace
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from typing import Any, ClassVar
from unittest.mock import patch

import pygame

from engine.models import Cell, Direction
from shell.config import Config, ConfigLoader
from shell.highscores import HighscoreManager
from shell.renderer import Renderer
from shell.rendering.animation import DeathAnimation, MovementAnimation
from shell.resources import resource_path
from tests.test_engine import make_engine

ROOT = Path(__file__).resolve().parents[1]


class PersistenceAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'scores.json'
        self.manager = HighscoreManager(str(self.path))

    def test_score_validation_matrix(self) -> None:
        for name in ('', ' ', 'abcdefghijk', 'A!', 'A\nB', None, 42):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.manager.add(name, 0)  # type: ignore[arg-type]
        for score in (-1, True, False, 1.5, '2', None):
            with self.subTest(score=score), self.assertRaises(ValueError):
                self.manager.add('A', score)  # type: ignore[arg-type]
        for name in ('A', '123', 'A B', 'abcdefghij'):
            self.manager.add(name, 0)
        self.assertEqual(len(self.manager.scores), 4)

    def test_top_ten_order_ties_and_round_trip(self) -> None:
        for i in range(25):
            self.manager.add('P' + str(i), i)
        self.manager.add('Tie', 24)
        self.assertEqual(len(self.manager.scores), 10)
        self.assertEqual([e['score'] for e in self.manager.scores],
                         [24, 24, *range(23, 15, -1)])
        self.manager.save()
        loaded = HighscoreManager(str(self.path))
        loaded.load()
        self.assertEqual(loaded.scores, self.manager.scores)
        loaded.load()
        self.assertEqual(len(loaded.scores), 10)

    def test_bad_records_skipped_independently(self) -> None:
        records: list[Any] = [
            None, [], {}, {'name': 'A'}, {'score': 1},
            {'name': 'A!', 'score': 1}, {'name': 'A', 'score': True},
            {'name': 'Good', 'score': 7}]
        self.path.write_text(json.dumps(records))
        with contextlib.redirect_stdout(io.StringIO()):
            self.manager.load()
        self.assertEqual(self.manager.scores, [{'name': 'Good', 'score': 7}])

    def test_missing_invalid_and_unreadable_files(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()):
            self.manager.load()
            self.assertEqual(self.manager.scores, [])
            for raw in (b'bad', b'{}', b'null', b'\xff'):
                self.path.write_bytes(raw)
                self.manager.load()
                self.assertEqual(self.manager.scores, [])
            with patch('builtins.open', side_effect=PermissionError('denied')):
                self.manager.load()
                self.manager.save()

    def test_oversized_integer_in_score_file_does_not_crash(self) -> None:
        self.path.write_text('[{"name":"A","score":' + '9' * 10000 + '}]')
        with contextlib.redirect_stdout(io.StringIO()):
            self.manager.load()
        self.assertEqual(self.manager.scores, [])

    def test_huge_timeout_falls_back_instead_of_overflow(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()):
            config = ConfigLoader.parse({'level_max_time': 10**400})
        self.assertEqual(config.level_timeout, Config().level_timeout)

    def test_source_and_frozen_resource_paths(self) -> None:
        self.assertEqual(Path(resource_path('assets')), ROOT / 'assets')
        with patch('sys._MEIPASS', self.temp.name, create=True):
            self.assertEqual(Path(resource_path('assets')),
                             Path(self.temp.name) / 'assets')


class RenderingAuditTests(unittest.TestCase):
    env: ClassVar[Any]

    @classmethod
    def setUpClass(cls) -> None:
        cls.env = patch.dict(os.environ, {
            'SDL_VIDEODRIVER': 'dummy', 'SDL_AUDIODRIVER': 'dummy'})
        cls.env.start()
        pygame.init()
        pygame.display.set_mode((1280, 720))

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()
        cls.env.stop()

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.config = Config(highscore_filename=str(
            Path(self.temp.name) / 'scores.json'))
        screen = pygame.display.set_mode((1280, 720))
        with patch('pygame.display.set_mode', return_value=screen):
            with contextlib.redirect_stdout(io.StringIO()):
                self.renderer = Renderer(self.config)

    def key(self, code: int, text: str = '') -> pygame.event.Event:
        return pygame.event.Event(pygame.KEYDOWN, key=code, unicode=text)

    def frames(self, batches: list[list[pygame.event.Event]]) -> None:
        events = iter([*batches, [pygame.event.Event(pygame.QUIT)]])
        with patch('pygame.event.get', side_effect=lambda: next(events)):
            self.renderer.run()

    def test_decode_every_image_asset(self) -> None:
        files = sorted((ROOT / 'assets').rglob('*'))
        images = [p for p in files if p.suffix.lower() in ('.png', '.jpg')]
        self.assertTrue(images)
        for path in images:
            with self.subTest(path=str(path.relative_to(ROOT))):
                image = pygame.image.load(str(path))
                self.assertGreater(image.get_width(), 0)
                self.assertGreater(image.get_height(), 0)

    def test_all_screens_and_all_ten_levels_render(self) -> None:
        r = self.renderer
        r.draw_menu()
        r.draw_highscores()
        r.draw_instructions()
        r.start_game()
        assert r.engine is not None
        for level in range(1, 11):
            self.assertEqual(r.engine.level, level)
            r.draw_game()
            layout = r.game_renderer.layout
            self.assertGreater(layout.cell_width, 0)
            self.assertGreater(layout.cell_height, 0)
            r.engine.skip_level()
            r.update_game(0.01)
        self.assertEqual(r.current_screen, 'game_won')
        r.draw_game_over_or_won(True)
        r.draw_game_over_or_won(False)
        r.draw_name_input()
        r.draw_pause()
        r.highscore_manager.add('Player1', 100)
        r.draw_highscores()

    def test_menu_navigation_and_wraparound(self) -> None:
        r = self.renderer
        self.frames([[self.key(pygame.K_UP)], [self.key(pygame.K_DOWN)]])
        self.assertEqual(r.selected_option, 0)
        self.frames([[self.key(pygame.K_DOWN), self.key(pygame.K_RETURN)]])
        self.assertEqual(r.current_screen, 'highscores')
        self.frames([[self.key(pygame.K_ESCAPE)],
                     [self.key(pygame.K_DOWN), self.key(pygame.K_RETURN)]])
        self.assertEqual(r.current_screen, 'instructions')
        self.frames([[self.key(pygame.K_ESCAPE)]])
        self.assertEqual(r.current_screen, 'menu')

    def test_mouse_menu_and_all_cheats(self) -> None:
        r = self.renderer
        r.draw_menu()
        start = r.menu_rects[0].center
        self.frames([[pygame.event.Event(pygame.MOUSEMOTION, pos=start)],
                     [pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                         pos=start, button=1)]])
        self.assertEqual(r.current_screen, 'playing')
        assert r.engine is not None
        r.draw_game()
        for key in (1, 2, 3, 5, 6, 4):
            rect = r.game_renderer.cheat_panel.cheat_rects[key]
            self.assertEqual(r.game_renderer.get_clicked_cheat(rect.center),
                             key)
            self.frames([[pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                             pos=rect.center, button=1)]])
        self.assertEqual(r.engine.level, 2)
        self.assertEqual(r.engine.lives, 3)
        self.assertFalse(r.engine.invincible or r.engine.freeze
                         or r.engine.speed)
        self.assertIsNone(r.game_renderer.get_clicked_cheat((-1, -1)))

    def test_result_name_validation_save_and_reload(self) -> None:
        r = self.renderer
        r.start_game()
        assert r.engine is not None
        r.engine.score = 123
        for screen in ('game_won', 'game_over'):
            r.current_screen = screen
            r.draw_game_over_or_won(screen == 'game_won')
            assert r.result_continue_button_rect is not None
            pos = r.result_continue_button_rect.center
            self.frames([[pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                             pos=pos, button=1)]])
            self.assertEqual(r.current_screen, 'new_player')
            self.frames([[self.key(pygame.K_RETURN)]])
            self.assertTrue(r.message)
            self.frames([[self.key(pygame.K_a, char)
                          for char in 'Ab1!é123456789']])
            self.assertEqual(r.player_name, 'Ab11234567')
            self.frames([[self.key(pygame.K_BACKSPACE)]])
            self.assertEqual(r.player_name, 'Ab1123456')
            r.draw_name_input()
            assert r.name_input_button_rect is not None
            pos = r.name_input_button_rect.center
            self.frames([[pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                             pos=pos, button=1)]])
            self.assertEqual(r.current_screen, 'menu')
        manager = HighscoreManager(r.config.highscore_filename)
        manager.load()
        self.assertEqual(len(manager.scores), 2)
        self.assertEqual(manager.scores[0]['score'], 123)

    def test_timeout_death_animation_finishes_and_shows_result(self) -> None:
        r = self.renderer
        r.start_game()
        assert r.engine is not None
        r.draw_game()
        r.engine.lives = 1
        r.engine.level_timer = 0.01
        with patch('pygame.time.get_ticks', return_value=1000):
            r.update_game(0.1)
            self.assertTrue(r.game_renderer.is_death_animation_active())
        with patch('pygame.time.get_ticks', return_value=2000):
            r.draw_game()
            r.update_game(0.1)
        self.assertEqual(r.current_screen, 'game_over')
        self.assertFalse(r.game_renderer.is_death_animation_active())

    def test_ghost_contact_animation_with_and_without_freeze(self) -> None:
        from tests.support import make_ghost
        r = self.renderer
        for frozen in (False, True):
            with self.subTest(frozen=frozen):
                r.engine = make_engine()
                r.current_screen = 'playing'
                r.engine.freeze = frozen
                r.engine.ghosts = [make_ghost(Cell(1, 3))]
                r.engine.set_direction(Direction.EAST)
                r.engine.player_accumulator = 0.1
                r.draw_game()
                with patch('pygame.time.get_ticks', return_value=1000):
                    r.update_game(0.1)
                self.assertEqual(r.engine.lives, 2)
                self.assertTrue(r.game_renderer.is_death_animation_active())
                for now in range(1100, 3100, 100):
                    with patch('pygame.time.get_ticks', return_value=now):
                        r.update_game(0.01)
                        r.draw_game()
                    if not r.game_renderer.is_death_animation_active():
                        break
                self.assertFalse(r.game_renderer.is_death_animation_active())
                self.assertEqual(r.current_screen, 'playing')

    def test_all_movement_key_mappings(self) -> None:
        r = self.renderer
        r.start_game()
        assert r.engine is not None
        for key, direction in (
                (pygame.K_UP, Direction.NORTH), (pygame.K_w, Direction.NORTH),
                (pygame.K_DOWN, Direction.SOUTH),
                (pygame.K_s, Direction.SOUTH),
                (pygame.K_LEFT, Direction.WEST), (pygame.K_a, Direction.WEST),
                (pygame.K_RIGHT, Direction.EAST),
                (pygame.K_d, Direction.EAST)):
            with self.subTest(key=key):
                self.frames([[self.key(key)]])
                self.assertEqual(r.engine.pacu.wanted_direction, direction)

    def test_movement_interpolation_and_teleport(self) -> None:
        snapshot = make_engine().get_snapshot()
        animation = MovementAnimation()
        for progress in (0, 0.5, 1):
            sample = replace(snapshot, pacu_previous_position=Cell(0, 0),
                             pacu_position=Cell(0, 1),
                             player_step_progress=progress)
            self.assertEqual(animation.get_player_visual_position(sample),
                             (0, progress))
        sample = replace(snapshot, pacu_previous_position=Cell(0, 0),
                         pacu_position=Cell(2, 2), player_step_progress=0.5)
        self.assertEqual(animation.get_player_visual_position(sample), (2, 2))

    def test_death_animation_boundaries(self) -> None:
        a = DeathAnimation()
        self.assertFalse(a.is_finished())
        self.assertEqual(a.get_removed_blocks(), [])
        with patch('pygame.time.get_ticks', return_value=1000):
            a.start_contact()
            self.assertTrue(a.is_contact_phase())
            self.assertEqual(a.get_contact_elapsed(), 0)
            a.start()
            self.assertEqual(a.get_progress(), 0)
        self.assertEqual(len(set(a.blocks)), 256)
        with patch('pygame.time.get_ticks', return_value=1400):
            self.assertEqual(a.get_progress(), 0.5)
            self.assertEqual(len(a.get_removed_blocks()), 128)
        with patch('pygame.time.get_ticks', return_value=1800):
            self.assertTrue(a.is_finished())
            self.assertEqual(len(a.get_removed_blocks()), 256)
        a.reset()
        self.assertFalse(a.active)
        self.assertEqual(a.blocks, [])
        self.assertEqual(a.interpolate((0, 0), (2, 2), -1), (0, 0))
        self.assertEqual(a.interpolate((0, 0), (2, 2), 2), (2, 2))
        self.assertTrue(a.has_contact((0, 0), (0, 1), 10, 10, 10))
        self.assertFalse(a.has_contact((0, 0), (0, 1), 10, 10, 9))


class CollisionAuditTests(unittest.TestCase):
    def test_all_overlapping_ghost_states(self) -> None:
        import itertools
        from engine.creatures import GhostState
        from tests.support import make_ghost
        for states in itertools.product(GhostState, repeat=4):
            for invincible in (False, True):
                with self.subTest(states=states, invincible=invincible):
                    e = make_engine()
                    e.invincible = invincible
                    e.ghosts = [make_ghost(e.pacu.position, s) for s in states]
                    lethal = GhostState.CHASE in states and not invincible
                    self.assertEqual(e._handle_collisions(), lethal)
                    self.assertEqual(e.lives, 3 - lethal)
                    self.assertEqual(e.score, states.count(
                        GhostState.FRIGHTENED) * e.config.points_per_ghost)

    def test_normal_ghost_on_supergum_costs_life_without_pickup(self) -> None:
        from tests.support import make_ghost
        e = make_engine()
        target = Cell(1, 3)
        e.supergums = {target}
        e.ghosts = [make_ghost(target)]
        e.set_direction(Direction.EAST)
        e.player_accumulator = 0.1
        e.dt_update(0.1)
        self.assertEqual((e.lives, e.score), (2, 0))
        self.assertIn(target, e.supergums)

    def test_save_failure_preserves_existing_leaderboard(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'scores.json'
            manager = HighscoreManager(str(path))
            manager.add('Old', 100)
            manager.save()
            original = path.read_bytes()
            manager.add('New', 200)
            with patch('shell.highscores.json.dump',
                       side_effect=OSError('disk full')):
                with contextlib.redirect_stdout(io.StringIO()):
                    manager.save()
            self.assertEqual(path.read_bytes(), original)
