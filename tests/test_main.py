"""Entry-point error handling and real headless application smoke tests."""

import contextlib
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from typing import Any

import pygame

from engine.errors import EngineError, GridError, MazeAdapterError
from shell.config import Config

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    'pacman_entry', ROOT / 'pac-man.py')
assert SPEC is not None and SPEC.loader is not None
entry = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(entry)


class MainTests(unittest.TestCase):
    def setUp(self) -> None:
        self.stdout, self.stderr = io.StringIO(), io.StringIO()
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(contextlib.redirect_stdout(self.stdout))
        self.stack.enter_context(contextlib.redirect_stderr(self.stderr))
        self.stack.enter_context(patch.object(
            sys, 'argv', ['pac-man.py', 'settings.json']))
        self.load = self.stack.enter_context(
            patch.object(entry.ConfigLoader, 'load_config'))
        self.renderer = self.stack.enter_context(
            patch.object(entry, 'Renderer'))
        self.quit = self.stack.enter_context(
            patch.object(entry.pygame, 'quit'))
        self.config = Config()
        self.load.return_value = self.config

    def test_argument_count_validation(self) -> None:
        for args in ([], ['pac-man.py'], ['pac-man.py', 'a', 'b']):
            with self.subTest(args=args), patch.object(sys, 'argv', args):
                entry.main()
        self.assertEqual(self.stdout.getvalue().count('Usage:'), 3)
        self.load.assert_not_called()
        self.renderer.assert_not_called()
        self.quit.assert_not_called()

    def test_valid_arguments_start_run_and_cleanup_in_order(self) -> None:
        events: list[str] = []
        renderer = self.renderer.return_value

        def load(filename: str) -> Config:
            events.append('load')
            return self.config

        def initialize(config: Config) -> Any:
            events.append('init')
            return renderer

        self.load.side_effect = load
        self.renderer.side_effect = initialize
        renderer.run.side_effect = lambda: events.append('run')
        self.quit.side_effect = lambda: events.append('quit')
        entry.main()
        self.load.assert_called_once_with('settings.json')
        self.renderer.assert_called_once_with(self.config)
        renderer.run.assert_called_once_with()
        self.quit.assert_called_once_with()
        self.assertEqual(events, ['load', 'init', 'run', 'quit'])
        self.assertEqual(self.stdout.getvalue() + self.stderr.getvalue(), '')

    def test_filename_with_spaces_and_unicode_passed_unchanged(self) -> None:
        filename = 'folder with spaces/réglages.json'
        with patch.object(sys, 'argv', ['pac-man.py', filename]):
            entry.main()
        self.load.assert_called_once_with(filename)

    def test_invalid_config_does_not_initialize_pygame(self) -> None:
        self.load.side_effect = ValueError('missing configuration')
        entry.main()
        self.assertIn('Error: missing configuration', self.stdout.getvalue())
        self.renderer.assert_not_called()
        self.quit.assert_not_called()

    def test_engine_init_errors_reported_and_cleaned(self) -> None:
        for error in (EngineError('engine'), GridError('grid'),
                      MazeAdapterError('maze')):
            with self.subTest(error=error):
                self.renderer.side_effect = error
                self.quit.reset_mock()
                entry.main()
                self.quit.assert_called_once_with()
                self.assertIn(str(error), self.stderr.getvalue())
        self.assertIn('Cannot continue the game', self.stderr.getvalue())

    def test_engine_error_during_run_is_reported_and_cleaned(self) -> None:
        self.renderer.return_value.run.side_effect = MazeAdapterError('failed')
        entry.main()
        self.assertIn('failed', self.stderr.getvalue())
        self.quit.assert_called_once_with()

    def test_keyboard_interrupt_during_init_and_run(self) -> None:
        for stage in ('init', 'run'):
            with self.subTest(stage=stage):
                self.renderer.side_effect = None
                self.renderer.return_value.run.side_effect = None
                self.quit.reset_mock()
                if stage == 'init':
                    self.renderer.side_effect = KeyboardInterrupt()
                else:
                    self.renderer.return_value.run.side_effect = (
                        KeyboardInterrupt())
                entry.main()
                self.quit.assert_called_once_with()
        self.assertEqual(self.stdout.getvalue().count('interrupted'), 2)

    def test_display_and_asset_errors_reported_without_traceback(self) -> None:
        for error in (pygame.error('display unavailable'),
                      FileNotFoundError('missing sprite'),
                      PermissionError('asset permission denied')):
            for stage in ('init', 'run'):
                with self.subTest(error=error, stage=stage):
                    self.renderer.side_effect = None
                    self.renderer.return_value.run.side_effect = None
                    self.quit.reset_mock()
                    if stage == 'init':
                        self.renderer.side_effect = error
                    else:
                        self.renderer.return_value.run.side_effect = error
                    entry.main()
                    self.quit.assert_called_once_with()
                    self.assertIn(str(error), self.stderr.getvalue())

    def test_unexpected_errors_propagate_but_cleanup_runs(self) -> None:
        self.renderer.return_value.run.side_effect = RuntimeError('bug')
        with self.assertRaisesRegex(RuntimeError, 'bug'):
            entry.main()
        self.quit.assert_called_once_with()


class HeadlessApplicationTests(unittest.TestCase):
    def run_python(
        self, args: list[str], cwd: str,
    ) -> subprocess.CompletedProcess[str]:
        env = dict(os.environ, SDL_VIDEODRIVER='dummy',
                   SDL_AUDIODRIVER='dummy', PYGAME_HIDE_SUPPORT_PROMPT='1')
        return subprocess.run([sys.executable, *args], cwd=cwd, env=env,
                              capture_output=True, text=True, timeout=30)

    def test_command_line_usage_and_missing_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            for args, message in (([], 'Usage:'),
                                  (['one', 'two'], 'Usage:'),
                                  (['missing.json'], 'not found')):
                with self.subTest(args=args):
                    result = self.run_python([str(ROOT / 'pac-man.py'), *args],
                                             directory)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn(message, result.stdout)
                    self.assertNotIn('Traceback', result.stderr)

    def test_real_entrypoint_renders_menu_then_quits(self) -> None:
        # Start from another cwd, exercising resource lookup as packaged users
        # do. All highscore I/O remains within the temporary directory.
        script = '''
import runpy
import sys
import pygame
root, config = sys.argv[1:]
sys.path.insert(0, root)
sys.argv = [root + '/pac-man.py', config]
original_get = pygame.event.get
calls = 0
def events():
    global calls
    calls += 1
    if calls == 2:
        return [pygame.event.Event(pygame.QUIT)]
    return original_get()
pygame.event.get = events
runpy.run_path(sys.argv[0], run_name='__main__')
assert calls == 2, calls
assert not pygame.get_init()
'''
        with tempfile.TemporaryDirectory() as directory:
            for contents in ('{}', '{broken json', '[]'):
                with self.subTest(contents=contents):
                    path = Path(directory) / 'settings.json'
                    path.write_text(contents, encoding='utf-8')
                    result = self.run_python(
                        ['-c', script, str(ROOT), str(path)], directory)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertNotIn('Traceback', result.stderr)

    def test_real_game_loop_input_pause_cheats_and_exit(self) -> None:
        script = '''
import sys
import pygame
sys.path.insert(0, sys.argv[1])
from shell.config import Config
from shell.renderer import Renderer
from engine.models import Direction, GameState
renderer = Renderer(Config())
def key(code):
    return pygame.event.Event(pygame.KEYDOWN, key=code, unicode='')
frames = [
    [key(pygame.K_RETURN)],
    [key(pygame.K_RIGHT), key(pygame.K_1), key(pygame.K_2)],
    [key(pygame.K_p)],
    [key(pygame.K_LEFT), key(pygame.K_3)],
    [key(pygame.K_p), key(pygame.K_5)],
    [key(pygame.K_4)],
    [key(pygame.K_ESCAPE)],
    [pygame.event.Event(pygame.QUIT)],
]
index = 0
def events():
    global index
    e = renderer.engine
    if index == 2:
        assert e.pacu.wanted_direction == Direction.EAST
        assert e.invincible and e.freeze
    if index == 4:
        assert renderer.is_paused and e.state == GameState.PAUSED
        assert e.pacu.wanted_direction == Direction.EAST
        assert not e.speed
    if index == 5:
        assert not renderer.is_paused and e.lives == 4
    if index == 6:
        assert e.level == 2 and e.state == GameState.PLAYING
    if index == 7:
        assert renderer.current_screen == 'menu'
    assert index < len(frames), 'loop did not terminate'
    result = frames[index]
    index += 1
    return result
pygame.event.get = events
try:
    renderer.run()
    assert index == len(frames)
finally:
    pygame.quit()
'''
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_python(['-c', script, str(ROOT)], directory)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn('Traceback', result.stderr)
