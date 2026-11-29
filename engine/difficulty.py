from dataclasses import dataclass
import math
from typing import Final

EASIEST_ACCURACY: Final[float] = 0.25
HARDEST_ACCURACY: Final[float] = 0.90

EASIEST_GHOST_STEP_TIME: Final[float] = 0.35
HARDEST_GHOST_STEP_TIME: Final[float] = 0.2  # Matches PLAYER_INTERVAL (0.15s)
GHOST_STEP_FLOOR: Final[float] = 0.12

EASIEST_HUNTERS: Final[int] = 1
HARDEST_HUNTERS: Final[int] = 4


@dataclass(frozen=True)
class DifficultyProfile:
    """Read-only difficulty settings for a single level."""

    accuracy: float
    ghost_step_time: float
    hunters: int


def _lerp(start: float, end: float, progress: float) -> float:
    """Linearly interpolate between start and end by progress in [0, 1]."""
    return start + progress * (end - start)


def compute_difficulty_profile(
    level_index: int, total_levels: int
) -> DifficultyProfile:
    """Compute an interpolated DifficultyProfile for a 0-based level index."""
    if total_levels <= 1:
        progress = 0.0
    else:
        raw_progress = level_index / (total_levels - 1)
        progress = max(0.0, min(1.0, raw_progress))

    raw_accuracy = _lerp(EASIEST_ACCURACY, HARDEST_ACCURACY, progress)
    accuracy = max(0.0, min(1.0, raw_accuracy))

    raw_step_time = _lerp(
        EASIEST_GHOST_STEP_TIME, HARDEST_GHOST_STEP_TIME, progress
    )
    ghost_step_time = max(GHOST_STEP_FLOOR, raw_step_time)

    raw_hunters = _lerp(
        float(EASIEST_HUNTERS), float(HARDEST_HUNTERS), progress
    )
    hunters = max(1, min(4, math.floor(raw_hunters + 0.5)))

    return DifficultyProfile(
        accuracy=accuracy,
        ghost_step_time=ghost_step_time,
        hunters=hunters,
    )
