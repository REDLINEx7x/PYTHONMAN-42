
"""Configuration models and robust JSON loading for Pac-Man."""

import json
from dataclasses import dataclass, field
from typing import Any, Sequence, cast
from engine.gameengine import LevelSettings


MIN_LEVEL_SIZE = 4
MAX_LEVEL_SIZE = 35
MIN_LEVEL_COUNT = 10
LEVEL_MAX_TIME = 1000
MAX_LIVES = 100
MAX_POINTS_PER_PACGUM = 1000
MAX_PONTS_PER_SUPER_PACGUME = 1000
MAX_POINTS_PER_GHOSTS = 1000


@dataclass
class LevelConfig:
    """Dimensions of a game level."""

    width: int = 15
    height: int = 11


@dataclass
class Config:
    """Validated game settings with safe fallback values."""

    highscore_filename: str = "highscores.json"
    lives: int = 3
    points_per_pacgum: int = 10
    points_per_super_pacgum: int = 50
    points_per_ghost: int = 200
    seed: int = 42
    level_max_time: int = 90
    level_timeout: float = 90.0
    levels: Sequence[LevelSettings] = field(
        default_factory=lambda: [
            LevelConfig(15, 11),
            LevelConfig(15, 13),
            LevelConfig(17, 13),
            LevelConfig(17, 15),
            LevelConfig(19, 15),
            LevelConfig(19, 17),
            LevelConfig(21, 17),
            LevelConfig(21, 19),
            LevelConfig(23, 19),
            LevelConfig(25, 21),
        ]
    )


class ConfigLoader:
    """Read, validate, and normalize a Pac-Man configuration file."""

    @staticmethod
    def load(filename: str) -> dict[str, Any]:
        """Load a JSON object, ignoring full lines beginning with # or //."""
        try:
            with open(filename, "r", encoding="utf-8") as file:
                lines = [
                    line for line in file
                    if not line.lstrip().startswith(("#", "//"))
                ]

            data: Any = json.loads("".join(lines))

            if not isinstance(data, dict):
                print(
                    "Warning: Config must be a JSON object. "
                    "Using defaults."
                )
                return {}

            return data

        except FileNotFoundError:
            raise ValueError(
                f"Configuration file not found: {filename}"
            )

        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            print(
                f"Warning: Cannot load {filename}: {error}. "
                "Using defaults."
            )
            return {}

    @staticmethod
    def parse(data: dict[str, Any]) -> Config:
        """Validate known settings and retain defaults for invalid values."""
        config = Config()

        # Validate the built-in default level
        default_level = LevelConfig()

        if (
            type(default_level.width) is not int
            or type(default_level.height) is not int
            or default_level.width < MIN_LEVEL_SIZE
            or default_level.width > MAX_LEVEL_SIZE
            or default_level.height < MIN_LEVEL_SIZE
            or default_level.height > MAX_LEVEL_SIZE
        ):
            raise ValueError(
                "Invalid default level configuration."
            )

        # Validate the built-in default level list
        if len(config.levels) < MIN_LEVEL_COUNT:
            raise ValueError(
                "Default levels list must contain at least 10 levels."
            )

        for index, level in enumerate(config.levels, start=1):
            if (
                not isinstance(level, LevelConfig)
                or type(level.width) is not int
                or type(level.height) is not int
                or level.width < MIN_LEVEL_SIZE
                or level.width > MAX_LEVEL_SIZE
                or level.height < MIN_LEVEL_SIZE
                or level.height > MAX_LEVEL_SIZE
            ):
                raise ValueError(
                    f"Invalid built-in default level {index}."
                )

        numeric_fields = (
            ("lives", 1, MAX_LIVES),
            ("points_per_pacgum", 0, MAX_POINTS_PER_PACGUM),
            ("points_per_super_pacgum", 0, MAX_PONTS_PER_SUPER_PACGUME),
            ("points_per_ghost", 0, MAX_POINTS_PER_GHOSTS),
            ("pacgum", 0, MAX_POINTS_PER_PACGUM),
            ("level_max_time", 1, LEVEL_MAX_TIME),
        )

        for name, minimum, maximum in numeric_fields:
            if name not in data:
                continue

            value = data[name]

            if (
                type(value) is int
                and value >= minimum
                and value <= maximum
            ):
                setattr(config, name, value)
                if name == "level_max_time":
                    config.level_timeout = float(value)
            else:
                print(
                    f"Warning: Invalid {name}. Using default."
                )

        if "seed" in data:
            seed = data["seed"]

            if type(seed) is int and seed > 0:
                config.seed = seed
            else:
                print(
                    "Warning: Invalid seed. Using default."
                )

        if "highscore_filename" in data:
            filename = data["highscore_filename"]

            if (
                isinstance(filename, str) and filename.strip()
                and '\0' not in filename
            ):
                config.highscore_filename = filename
            else:
                print(
                    "Warning: Invalid highscore_filename. "
                    "Using default."
                )

        if "level" in data:
            levels = data["level"]

            if not isinstance(levels, list) or not levels:
                print(
                    "Warning: Invalid level list. "
                    "Using defaults."
                )

            else:
                valid_levels: list[LevelConfig] = []

                for index, level in enumerate(levels, start=1):
                    if not isinstance(level, dict):
                        print(
                            f"Warning: Invalid level {index}. "
                            "Using default."
                        )
                        valid_levels.append(LevelConfig())
                        continue

                    width = level.get("width")
                    height = level.get("height")

                    if (
                        type(width) is not int
                        or type(height) is not int
                        or width < MIN_LEVEL_SIZE
                        or width > MAX_LEVEL_SIZE
                        or height < MIN_LEVEL_SIZE
                        or height > MAX_LEVEL_SIZE
                    ):
                        print(
                            f"Warning: Invalid dimensions for "
                            f"level {index}. Using default."
                        )
                        valid_levels.append(LevelConfig())
                        continue

                    valid_levels.append(
                        LevelConfig(width, height)
                    )
                if len(valid_levels) < MIN_LEVEL_COUNT:
                    print(
                        "Warning: At least 10 levels are required. "
                        "Adding missing default levels."
                    )

                    valid_levels.extend(
                        cast(list[LevelConfig], config.levels[
                            len(valid_levels):MIN_LEVEL_COUNT
                        ])
                    )

                config.levels = valid_levels

        return config

    @staticmethod
    def load_config(filename: str) -> Config:
        """Read a file and return validated settings."""
        return ConfigLoader.parse(
            ConfigLoader.load(filename)
        )
