*This project has been created as part of the 42 curriculum by moamhouc, hiouzddou.*

# PYTHONMAN-42

## Description

PYTHONMAN-42 recreates Pac-Man in Python with pygame-ce. Collect the dots in
generated mazes, avoid four ghosts, and use power pellets to turn the chase
around. Complete every level to win and record your score in a local top-10
leaderboard.

The project separates game rules from graphics, integrates the assigned external
A-Maze-ing generator, and supports configurable levels, scoring, lives, and time
limits. It includes a fullscreen interface, pause and result screens, animated
characters, and cheats for peer evaluation. The supplied configuration contains
10 levels.

## Instructions

### Requirements and installation

The commands below assume a Linux shell opened in the repository root.
You need Python 3.10 or later, `make`, and
[uv](https://docs.astral.sh/uv/getting-started/installation/).
A graphical desktop is required to play. Packaging also requires Bash and `zip`.

Keep the assigned wheel at
`mazegenerator-00001/mazegenerator-2.1.0-py3-none-any.whl`:
`pyproject.toml` installs the maze dependency from that local file.

```bash
make install
source .venv/bin/activate
```

`make install` runs `uv sync`, creating the project environment and installing
pygame-ce, the maze generator, PyInstaller, flake8, and mypy. Activation makes
the lint and packaging executables available in your shell.

### Run and debug

```bash
make run
```

With the environment activated, the equivalent command is:

```bash
python3 pac-man.py config.json
```

Exactly one configuration-file argument is required. To use a different JSON
configuration or start the Python debugger:

```bash
make run FILE=my-config.json
make debug FILE=config.json
```

Run from the repository root so relative configuration and highscore paths resolve
as expected. Missing or extra arguments print usage. A missing configuration file
prints an error and exits; malformed JSON produces a warning and uses defaults.

### Controls and game rules

| Input | Action |
| --- | --- |
| Arrow keys or W/A/S/D | Move through corridors |
| P | Pause or resume |
| Esc during gameplay | Return to the main menu |
| Esc in instructions or highscores | Return to the main menu |
| Esc at the main menu | Quit |
| Up/Down, then Enter | Select and activate a menu option |
| Left mouse button | Activate menu buttons and Power Panel cheats |
| Enter on a result screen | Continue to name entry |
| Backspace / Enter during name entry | Edit / submit your name |

You start with three lives by default. A normal ghost collision or an expired
level timer costs one life. If lives remain, the player and ghosts return to their
starting positions, the timer resets, and collected dots stay collected.
Collecting every regular and power pellet advances to the next level, preserving
score and remaining lives. Losing every life ends the game; finishing the last
level wins it. Both outcomes lead to a final-score screen and name entry.

Power pellets make ghosts frightened for five seconds. Eaten ghosts return to
their home corner after five seconds. The default rewards are 10 points per dot,
50 per power pellet, and 200 per eaten ghost.

### Cheat mode

During active, unpaused gameplay, use keys 1–6 or click the Power Panel:

| Key | Action |
| --- | --- |
| 1 | Toggle invincibility against ghost collisions |
| 2 | Toggle frozen ghost movement |
| 3 | Toggle player speed boost |
| 4 | Complete the current level immediately |
| 5 | Add one life, up to nine |
| 6 | Disable cheats and reduce lives above three to three |

Invincibility does not prevent a timeout from costing a life. Cheat-assisted
scores currently use the same leaderboard as other scores.

### Development checks

```bash
make lint
make test
```

`make lint` runs flake8 and mypy with the subject's required flags.
`make lint-strict` enables stricter type checking. `make test` invokes unittest
discovery in `tests/`, covering engine rules, configuration, startup, scores,
assets and headless UI flows. The latest run discovers 109 test methods; it is
not fully passing. Some tests still assume uncapped numeric settings; others
deliberately exercise optional direct-API or injected-error cases. See the
[latest acceptance status](project_management/acceptance_tests.md#latest-documentation-and-validation-status--2026-12-06)
for results, stale-test assumptions and confirmed issues. `make clean` removes
Python bytecode and mypy caches.

Run checks against the final submission code. The
[acceptance checklist](project_management/acceptance_tests.md) records release
validation and the remaining gameplay and publication checks.

## Configuration

[config.json](config.json) contains the supplied settings.
The loader accepts a JSON object and ignores full lines whose first non-whitespace
characters are `#` or `//`. Inline comments and trailing commas are not supported.
Unknown keys are ignored. Missing keys retain defaults; invalid known values
produce warnings and fall back to defaults.

| Key | Default | Accepted values / behavior |
| --- | --- | --- |
| `highscore_filename` | `"highscores.json"` | Nonblank path without a NUL character; relative to the launch directory |
| `lives` | `3` | Integer from 1 to 100 |
| `points_per_pacgum` | `10` | Integer from 0 to 1000 |
| `points_per_super_pacgum` | `50` | Integer from 0 to 1000 |
| `points_per_ghost` | `200` | Integer from 0 to 1000 |
| `seed` | `42` | Positive integer |
| `level_max_time` | `90` | Integer from 1 to 1000, in seconds, applied to every level |
| `level` | Ten levels listed below | Nonempty array of objects with integer `width` and `height`, each from 4 to 35 |

Booleans are not accepted as integer settings. Invalid level entries become
15 × 11 levels. A valid list shorter than ten entries is extended with the
remaining built-in defaults; longer lists are retained.

The built-in dimensions, in order, are:
15 × 11, 15 × 13, 17 × 13, 17 × 15, 19 × 15, 19 × 17, 21 × 17,
21 × 19, 23 × 19, and 25 × 21. The supplied `config.json` overrides level 7
with 23 × 21.

For example, this configuration changes the time limit and leaves other settings
at their defaults:

```json
{
    "level_max_time": 120,
    "seed": 42
}
```

The subject suggests a `pacgum` count setting. The current parser accepts a
`pacgum` value from 0 to 1000, but the engine does not use it: dots are placed in
reachable corridors. Power duration and ghost respawn delay are engine constants,
not configuration keys.

## Highscore

[HighscoreManager](shell/highscores.py) stores a JSON array of names and scores
in the configured file, for example:

```json
[
    {"name": "Player 1", "score": 1200},
    {"name": "Player 2", "score": 800}
]
```

Scores load when the application starts. After a win or loss, continue to name
entry and submit a name to save the result. Names must contain at most ten
characters and use letters, digits, or spaces; blank names are rejected. The
input screen accepts ASCII letters and digits. Scores must be non-negative
integers. Entries are sorted from highest to lowest and only the top ten remain.
The main menu provides a Highscores view.

JSON suits this small, local leaderboard: it needs no server or database, is easy
to inspect, and travels with the game. Missing, unreadable, or malformed files
produce warnings; invalid records are skipped. Save failures also produce a
warning. The containing folder must exist and be writable. Paths are resolved
from the working directory, not from the configuration file's directory.

## Maze Generation

The game uses the assigned `mazegenerator` 2.1.0 wheel. The integration lives in
[engine/adapter.py](engine/adapter.py), which calls `MazeGenerator` with:

- `size=(width, height)` from the level configuration;
- `entry_cell=(0, 0)` and `exit_cell=(width - 1, height - 1)`;
- `perfect=False` to request a maze with loops;
- the selected level seed.

The adapter copies the returned cells into the game's `Grid`; it does not rewrite
the generator. `Grid` validates dimensions, wall values, and agreement between
neighboring walls. Generator failures become a `MazeAdapterError`, handled by the
application's engine-error handler.

Level 1 uses the configured seed directly. Later levels draw seeds from a
separate pseudorandom generator initialized with that same seed. Consequently,
the sequence of later mazes currently repeats across new games with identical
settings. Ghost movement uses a separate random stream.

The player starts at the center, or the nearest open cell if the center is
blocked. Ghosts start in the four corners. Reachable corner cells receive power
pellets; other reachable cells receive dots, excluding the player's start.

To check the original assigned package during review, activate the environment
and reinstall the wheel supplied by the evaluator:

```bash
uv pip install --reinstall mazegenerator-00001/mazegenerator-2.1.0-py3-none-any.whl
make run
```

## Implementation

The renderer translates keyboard and mouse events into engine actions, updates
the engine with elapsed time, and draws a `GameSnapshot`. The engine owns the
score, lives, timer, level progression, pellets, and creature state.

Movement uses discrete grid steps with buffered direction input; graphics
interpolate between committed positions. Both players and ghosts rely on `Grid`
for movement rules. Ghosts use breadth-first pathfinding to chase the player,
mixed with random movement. Frightened ghosts choose moves that maximize path
distance from the player. Difficulty increases ghost chase accuracy and movement
speed as levels progress.

Collision handling checks overlapping positions before movement and after
individual moves. After a player step, contact is resolved before collecting
the destination pellet. Entering a cell occupied by a chasing ghost costs a life
and leaves its pellet untouched, including a power pellet. An already frightened
ghost is edible before the pickup; invincibility prevents a chasing ghost from
costing a life. Eaten ghosts do not award points repeatedly. A separate death animation renders contact and disappearance
before gameplay resumes or the result screen appears.

## General Software Architecture

| Module / directory | Responsibility |
| --- | --- |
| `pac-man.py` | CLI validation, configuration loading, application startup, top-level error handling |
| `shell/config.py` | Configuration data models, comment filtering, validation and defaults |
| `engine/adapter.py` | Interface to the external maze generator |
| `engine/grid.py`, `models.py`, `bfs.py` | Maze validation, wall movement, coordinates, directions, states and pathfinding |
| `engine/gameengine.py` | Game state, updates, collisions, scoring, progression and cheats |
| `engine/creatures.py`, `difficulty.py` | Player and ghost behavior, respawn state and per-level difficulty |
| `engine/snapshot.py` | Data passed from game logic to rendering |
| `shell/renderer.py` | pygame event loop and screen coordination |
| `shell/rendering/` | Maze, creatures, HUD, panels, assets, layout and animations |
| `shell/screens/` | Menu, instructions, highscores, pause, result and name-entry screens |
| `shell/highscores.py` | Leaderboard validation and JSON persistence |
| `shell/resources.py` | Asset lookup for source runs and PyInstaller bundles |
| `tests/` | Unittest regressions, configuration/file checks, simulations and headless UI tests |

`Renderer` owns an `Engine` during a game and a `HighscoreManager` for persistence.
`Engine` owns a `Grid`, a `Player`, and four `Ghost` objects. The engine has no
pygame rendering dependency, allowing game rules to be tested independently of
the graphical interface. Screen classes share `BaseScreen`; creature movement
shares the `Grid` API through composition.

## Packaging and Deployment

The build requires root `pac-man.spec` and `.itch.toml` files. They are currently
absent; restore them before following these commands. See
[packaging blockers](project_management/blockers.md).

From the repository root, after installation:

```bash
source .venv/bin/activate
bash package.sh
```

The script replaces `build/` and `dist/`, runs PyInstaller using
`pac-man.spec`, and produces `dist/pac-man.zip`. The specification
bundles assets and the maze dependency; the script adds `config.json`,
[INSTRUCTIONS.txt](INSTRUCTIONS.txt), and the itch.io launch manifest.
The archive contains the executable, `_internal` runtime directory, configuration,
and player instructions. Python does not need to be installed on the player's
machine.

Extract the whole archive into a writable folder. From that extracted folder:

```bash
chmod +x pac-man
./pac-man config.json
```

Keep `_internal` beside the executable. Launching without the required
configuration argument prints usage instead of starting the game.
The `.itch.toml` manifest supplies `config.json` when launched through itch.io's
Play action.

Build the Linux package on Linux; PyInstaller is not a cross-compiler.
See the [PyInstaller manual](https://pyinstaller.org/en/stable/).
Test the extracted archive on the intended target system before release.
Upload `dist/pac-man.zip` as a free, unlisted/private download on the chosen
gaming platform for evaluation.


## Project Management

The project team is **moamhouc and hiouzddou**. The implementation is divided into
game logic, graphical presentation, configuration/persistence, and packaging.
The Makefile provides repeatable development commands; current acceptance
results and remaining regression coverage are documented below.

Our [project-management index](project_management/README.md) lists the documents
and the one-minute presentation tour.

The [October 27 work split](project_management/work_split.md), edited for
readability, sits alongside the current progress records.

Our [timeline and release board](project_management/timeline.md) combines the
five development phases, key commit milestones, Mermaid Gantt and Kanban.
The [acceptance tests](project_management/acceptance_tests.md) define the final
walkthrough, and [decisions and risks](project_management/decisions_and_risks.md)
explain technical choices and release mitigations.
[Team organization](project_management/team_organization.md) records
who contributed each part. [Blockers](project_management/blockers.md) records
integration issues, measured work windows and release follow-up.


## Resources

- The 42 Pac-Man subject supplied with the assignment: requirements and defense scope.
- [Python documentation](https://docs.python.org/3/): language, exceptions, JSON,
  dataclasses and unittest.
- [pygame-ce documentation](https://pyga.me/docs/): events, surfaces, images and timing.
- [uv documentation](https://docs.astral.sh/uv/): environments and dependencies.
- [PyInstaller manual](https://pyinstaller.org/en/stable/): executable packaging.
- [flake8 documentation](https://flake8.pycqa.org/en/latest/): style checking.
- [mypy documentation](https://mypy.readthedocs.io/en/stable/): static typing.

### AI usage

AI assisted with source review, repository analysis, documentation, regression
tests, headless acceptance checks and test-fixture repairs. The working tree
includes AI-assisted tests in `tests/` and 160 added production class/function
docstrings. The documentation update checked that executable syntax was unchanged
after ignoring docstrings and separately accounting for concurrent user timing
edits. Historical commit attribution is kept separate from
these working-tree additions; human review and understanding remain the team
responsibility.

See [team contributions](project_management/team_organization.md) for commit
attribution.
