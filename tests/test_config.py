"""Configuration file I/O, validation matrices and isolation tests."""

import contextlib
import io
import itertools
import json
from pathlib import Path
import random
import tempfile
from typing import Any
import unittest
from unittest.mock import patch

from shell.config import Config, ConfigLoader, LevelConfig


class ConfigFileTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'settings.json'
        self.output = io.StringIO()
        redirect = contextlib.redirect_stdout(self.output)
        redirect.__enter__()
        self.addCleanup(redirect.__exit__, None, None, None)

    def load_text(self, text: str) -> dict[str, Any]:
        self.path.write_text(text, encoding='utf-8')
        return ConfigLoader.load(str(self.path))

    def test_valid_object_and_utf8(self) -> None:
        data = {'lives': 5, 'highscore_filename': 'résultats.json'}
        self.assertEqual(self.load_text(json.dumps(data, ensure_ascii=False)),
                         data)
        self.assertEqual(self.output.getvalue(), '')

    def test_comments_whitespace_crlf_and_no_final_newline(self) -> None:
        text = ('  # comment\r\n\t// comment\r\n{\r\n'
                ' # between fields\r\n "lives": 7,\r\n'
                ' "highscore_filename": "https://example/#score"\r\n}')
        self.assertEqual(self.load_text(text),
                         {'lives': 7,
                          'highscore_filename': 'https://example/#score'})

    def test_malformed_json_falls_back(self) -> None:
        for text in ('', ' \n', '# comment only', '// comment only', '{',
                     '{"lives": 4,}', "{'lives': 4}", '{} {}',
                     '{"lives": 4 // inline comment\n}', '\ufeff{}'):
            with self.subTest(text=text):
                self.assertEqual(self.load_text(text), {})
        self.assertIn('Warning:', self.output.getvalue())

    def test_nonobject_json_falls_back(self) -> None:
        for value in (None, [], [1], 'settings', 1, 1.5, True, False):
            with self.subTest(value=value):
                self.assertEqual(self.load_text(json.dumps(value)), {})
        self.assertIn('must be a JSON object', self.output.getvalue())

    def test_duplicate_keys_use_last_json_value(self) -> None:
        self.assertEqual(self.load_text('{"lives": 2, "lives": 6}'),
                         {'lives': 6})

    def test_missing_file_is_actionable_error(self) -> None:
        with self.assertRaisesRegex(ValueError, 'file not found'):
            ConfigLoader.load(str(self.path))

    def test_directory_permission_and_other_io_errors_fall_back(self) -> None:
        self.assertEqual(ConfigLoader.load(self.temp.name), {})
        for error in (PermissionError('denied'), OSError('read failed')):
            with self.subTest(error=error), patch(
                    'builtins.open', side_effect=error):
                self.assertEqual(ConfigLoader.load(str(self.path)), {})

    def test_invalid_utf8_falls_back(self) -> None:
        self.path.write_bytes(b'{"lives": "\xff"}')
        self.assertEqual(ConfigLoader.load(str(self.path)), {})

    def test_invalid_filename_falls_back_without_traceback(self) -> None:
        self.assertEqual(ConfigLoader.load('bad\0path.json'), {})

    def test_excessive_json_nesting_falls_back(self) -> None:
        self.assertEqual(self.load_text('[' * 2000 + ']' * 2000), {})

    def test_oversized_integer_falls_back(self) -> None:
        self.assertEqual(self.load_text('{"lives": ' + '9' * 10000 + '}'), {})

    def test_load_config_validates_and_pads(self) -> None:
        self.path.write_text(json.dumps({
            'lives': 5, 'points_per_ghost': 0,
            'level': [{'width': 4, 'height': 7}],
        }), encoding='utf-8')
        config = ConfigLoader.load_config(str(self.path))
        self.assertEqual(config.lives, 5)
        self.assertEqual(config.points_per_ghost, 0)
        self.assertEqual(len(config.levels), 10)
        self.assertEqual(config.levels[0], LevelConfig(4, 7))

    def test_nonfinite_json_numbers_are_not_valid_settings(self) -> None:
        data = self.load_text('{"lives": NaN, "seed": Infinity, '
                              '"level_max_time": -Infinity}')
        self.assertEqual(ConfigLoader.parse(data), Config())

    def test_checked_in_configuration_loads(self) -> None:
        path = Path(__file__).resolve().parents[1] / 'config.json'
        config = ConfigLoader.load_config(str(path))
        self.assertGreaterEqual(len(config.levels), 10)
        self.assertGreater(config.lives, 0)
        self.assertGreater(config.level_timeout, 0)


class ConfigValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        redirect = contextlib.redirect_stdout(io.StringIO())
        redirect.__enter__()
        self.addCleanup(redirect.__exit__, None, None, None)

    def test_defaults_are_independent(self) -> None:
        a, b = Config(), Config()
        a.levels[0].width = 99
        a.levels = list(a.levels[:-1])
        self.assertEqual(b, ConfigLoader.parse({}))
        self.assertEqual(len(b.levels), 10)
        self.assertEqual(b.levels[0].width, 15)
        self.assertEqual(b.level_timeout, 90)

    def test_constructor_timeout_setting_is_respected(self) -> None:
        self.assertEqual(Config(level_max_time=123).level_timeout, 123)

    def test_numeric_validation_matrix(self) -> None:
        fields = {'lives': 1, 'points_per_pacgum': 0,
                  'points_per_super_pacgum': 0, 'points_per_ghost': 0,
                  'level_max_time': 1, 'seed': 1}
        invalid: tuple[Any, ...] = (
            None, True, False, '10', '', [], {}, 1.5, 4.0,
            float('nan'), float('inf'), -float('inf'), -1)
        for name, minimum in fields.items():
            for value in (*invalid, minimum - 1, minimum, minimum + 1, 10**20):
                with self.subTest(name=name, value=value):
                    result = ConfigLoader.parse({name: value})
                    expected = (
                        value if type(value) is int and value >= minimum
                        else getattr(Config(), name))
                    self.assertEqual(getattr(result, name), expected)
                    self.assertIs(type(getattr(result, name)), int)

    def test_highscore_filename_validation(self) -> None:
        invalid: tuple[Any, ...] = (None, True, 1, [], {}, '', ' \t\n', 'a\0b')
        for value in invalid:
            with self.subTest(value=value):
                self.assertEqual(ConfigLoader.parse({
                    'highscore_filename': value}).highscore_filename,
                    Config().highscore_filename)
        for value in ('scores.json', 'folder/scores.json', 'résultats.json',
                      ' scores with spaces.json '):
            self.assertEqual(ConfigLoader.parse({
                'highscore_filename': value}).highscore_filename, value)

    def test_unknown_keys_are_ignored(self) -> None:
        data = {'unknown': 1, 'levels': [], 'level_timeout': 1,
                '__dict__': {}, 'parse': None}
        config = ConfigLoader.parse(data)
        self.assertEqual(vars(config), vars(Config()))

    def test_invalid_top_level_level_list_uses_defaults(self) -> None:
        invalid: tuple[Any, ...] = (None, False, 0, '', {}, (), [])
        for value in invalid:
            with self.subTest(value=value):
                self.assertEqual(ConfigLoader.parse({'level': value}),
                                 Config())

    def test_level_count_boundaries_padding_and_order(self) -> None:
        for count in (1, 9, 10, 11, 100):
            levels = [{'width': 4 + i % 30, 'height': 5 + i % 30}
                      for i in range(count)]
            config = ConfigLoader.parse({'level': levels})
            self.assertEqual(len(config.levels), max(10, count))
            self.assertEqual(config.levels[:count],
                             [LevelConfig(4 + i % 30, 5 + i % 30)
                              for i in range(count)])
            if count < 10:
                self.assertEqual(config.levels[count:],
                                 Config().levels[count:])

    def test_invalid_level_entries_keep_their_positions(self) -> None:
        invalid: tuple[Any, ...] = (
            None, [], 'level', 42, True, {}, {'width': 4}, {'height': 4})
        for value in invalid:
            with self.subTest(value=value):
                config = ConfigLoader.parse({'level': [
                    {'width': 4, 'height': 5}, value,
                    {'width': 6, 'height': 7}]})
                self.assertEqual(config.levels[:3],
                                 [LevelConfig(4, 5), LevelConfig(),
                                  LevelConfig(6, 7)])

    def test_level_dimension_validation_matrix(self) -> None:
        values: tuple[Any, ...] = (
            None, True, False, '4', 4.0, [], {}, -1, 0,
            3, 4, 5, 35, 36, 10**10)
        for width, height in itertools.product(values, repeat=2):
            with self.subTest(width=width, height=height):
                config = ConfigLoader.parse({'level': [
                    {'width': width, 'height': height}]})
                valid = (type(width) is int and type(height) is int
                         and 4 <= width <= 35 and 4 <= height <= 35)
                self.assertEqual(config.levels[0],
                                 LevelConfig(width, height) if valid
                                 else LevelConfig())

    def test_parse_does_not_mutate_or_alias_input(self) -> None:
        data = {'level': [{'width': 4, 'height': 5}], 'lives': 6}
        before = json.dumps(data, sort_keys=True)
        a = ConfigLoader.parse(data)
        b = ConfigLoader.parse(data)
        a.levels[0].width = 99
        a.levels[1].width = 98
        self.assertEqual(json.dumps(data, sort_keys=True), before)
        self.assertEqual(b.levels[0], LevelConfig(4, 5))
        self.assertEqual(b.levels[1], Config().levels[1])

    def test_invalid_defaults_fail_explicitly(self) -> None:
        with patch('shell.config.Config', return_value=Config(levels=[])):
            with self.assertRaisesRegex(ValueError, 'at least 10'):
                ConfigLoader.parse({})
        for level in (LevelConfig(3, 4), LevelConfig(4, 3),
                      LevelConfig(True, 4)):
            config = Config(levels=[level] * 10)
            with patch('shell.config.Config', return_value=config):
                with self.assertRaisesRegex(ValueError, 'default level 1'):
                    ConfigLoader.parse({})
        with patch('shell.config.LevelConfig', return_value=LevelConfig(0, 0)):
            with self.assertRaisesRegex(ValueError, 'default level config'):
                ConfigLoader.parse({})

    def test_randomized_json_settings_keep_valid_invariants(self) -> None:
        rng = random.Random(2026)
        values: list[Any] = [None, True, False, 0, -1, 1, 3, 4, 10,
                             '4', '', {}, [], 1.5]
        for case in range(500):
            data = {name: rng.choice(values) for name in
                    ('lives', 'seed', 'level_max_time', 'points_per_pacgum',
                     'points_per_super_pacgum', 'points_per_ghost',
                     'highscore_filename')}
            data['level'] = [rng.choice(values + [
                {'width': rng.choice(values), 'height': rng.choice(values)}])
                for _ in range(rng.randrange(15))]
            with self.subTest(case=case):
                config = ConfigLoader.parse(data)
                self.assertGreaterEqual(config.lives, 1)
                self.assertGreaterEqual(config.seed, 1)
                self.assertGreaterEqual(config.level_timeout, 1)
                for points in (config.points_per_pacgum,
                               config.points_per_super_pacgum,
                               config.points_per_ghost):
                    self.assertIs(type(points), int)
                    self.assertGreaterEqual(points, 0)
                self.assertGreaterEqual(len(config.levels), 10)
                for level in config.levels:
                    self.assertIs(type(level.width), int)
                    self.assertIs(type(level.height), int)
                    self.assertGreaterEqual(level.width, 4)
                    self.assertGreaterEqual(level.height, 4)
