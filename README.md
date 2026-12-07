*This project has been created as part of the 42 curriculum by moamhouc, hiouzddou.*

# Pac-Man

## Description

Pac-Man recreates the arcade game Pac-Man in Python with pygame-ce.
Collect the dots in generated mazes, avoid four ghosts, and use power pellets to
turn the chase around. Complete every level to win, then record your score in a
local top-10 leaderboard.

The goal of the project is a complete, playable and well-structured game:

- **Rules separated from graphics.** The game engine has no pygame dependency;
  the shell draws a read-only snapshot of it and sends it player actions.
- **External maze generator.** Mazes come from the assigned A-Maze-ing package
  (`mazegenerator` 2.1.0), used as supplied and never modified.
- **Configurable.** Lives, scoring, seed, time limit and level sizes are set in a
  JSON file that may contain comments.
- **Robust.** Bad configuration, bad score files and generator failures produce
  clear messages instead of tracebacks.
- **Evaluation friendly.** A cheat mode (keyboard or mouse) lets reviewers reach
  every feature quickly.

Features: ten or more levels with rising difficulty, four ghosts that chase and
flee, power pellets, per-level timer, lives, pause, animated characters and
death sequence, main menu, instructions, hall of fame (top 10), game-over and
victory screens with name entry, and a packaged Linux build.

## Instructions

### Requirements and installation

The commands assume a Linux shell opened in the repository root. You need
Python 3.10 or later, `make`, and
[uv](https://docs.astral.sh/uv/getting-started/installation/). A graphical
desktop is required to play. Packaging also needs Bash and `zip`.

Keep the assigned wheel at
`mazegenerator-00001/mazegenerator-2.1.0-py3-none-any.whl`: `pyproject.toml`
installs the maze dependency from that local file.

```bash
make install
source .venv/bin/activate
```

`make install` runs `uv sync`, which creates the project environment and installs
pygame-ce, the maze generator, PyInstaller, flake8 and mypy. Activating the
environment puts the lint and packaging tools on your `PATH`.

### Run and debug

```bash
make run
```

With the environment activated, the equivalent command is:

```bash
python3 pac-man.py config.json
```

Exactly one configuration-file argument is required. To use another
configuration, or to start the Python debugger:

```bash
make run FILE=my-config.json
make debug FILE=config.json
```

Run from the repository root so that relative configuration and highscore paths
resolve as expected. A missing or extra argument prints the usage line. A missing
configuration file prints an error and exits; a malformed JSON file prints a
warning and the defaults are used.

### Make targets

| Target | Action |
| --- | --- |
| `make install` | Create the environment and install dependencies |
| `make run` | Run the game (`FILE=` selects the configuration) |
| `make debug` | Run the game under `pdb` |
| `make lint` | flake8 and mypy with the subject's required flags |
| `make lint-strict` | flake8 and `mypy --strict` |
| `make test` | Run the unit tests in `tests/` |
| `make clean` | Remove Python bytecode and mypy caches |

### Controls

| Input | Action |
| --- | --- |
| Arrow keys or W / A / S / D | Move through corridors |
| P | Pause or resume |
| Esc during gameplay | Return to the main menu |
| Esc in Instructions or Highscores | Return to the main menu |
| Esc at the main menu | Quit |
| Up / Down, then Enter | Select and activate a menu option |
| Left mouse button | Activate menu buttons and Power Panel cheats |
| Enter on a result screen | Continue to name entry |
| Backspace / Enter during name entry | Edit / submit your name |

The pause screen offers two choices: **P** resumes, **Esc** returns to the main
menu. The game runs fullscreen.

### Game rules

- You start with three lives (configurable). Touching a chasing ghost, or letting
  the level timer expire, costs one life.
- With lives left, the player and the ghosts return to their starting positions
  and the level timer restarts. Collected dots stay collected.
- Collecting every dot and power pellet completes the level. Score and remaining
  lives carry over to the next level.
- Losing all lives ends the game. Finishing the last level wins it. Both
  outcomes show the final score and ask for your name.
- A power pellet makes ghosts frightened for five seconds. They run away, move
  more slowly, and can be eaten. An eaten ghost returns to its home corner after
  five seconds.
- Default points: 10 per dot, 50 per power pellet, 200 per eaten ghost.

### Cheat mode

During unpaused gameplay, press keys 1 to 6 or click a row of the Power Panel:

| Key | Action |
| --- | --- |
| 1 | Toggle invincibility against ghost collisions |
| 2 | Toggle frozen ghosts |
| 3 | Toggle player speed boost |
| 4 | Complete the current level immediately |
| 5 | Add one life, up to nine |
| 6 | Disable all cheats and reduce lives above three to three |

Invincibility does not prevent a timeout from costing a life. Scores earned with
cheats go to the same leaderboard as other scores.

### Development checks

```bash
make lint
make test
```

`make lint` runs flake8 and mypy with the flags required by the subject.
`make test` runs unittest discovery in `tests/`; the suites cover engine rules,
configuration, startup, scores, assets and headless interface flows. Acceptance
results, with commit hashes and remaining open items, are recorded in
[acceptance_tests.md](project_management/acceptance_tests.md).

## Configuration

[config.json](config.json) contains the supplied settings. The loader accepts one
JSON object. Full lines whose first non-blank characters are `#` or `//` are
treated as comments and ignored. Inline comments and trailing commas are not
supported. Unknown keys are ignored. Missing keys keep their defaults, and an
invalid known value prints a warning and falls back to its default.

| Key | Default | Accepted values and behavior |
| --- | --- | --- |
| `highscore_filename` | `"highscores.json"` | Non-blank path without a NUL character, relative to the launch directory |
| `lives` | `3` | Integer from 1 to 100 |
| `points_per_pacgum` | `10` | Integer from 0 to 1000 |
| `points_per_super_pacgum` | `50` | Integer from 0 to 1000 |
| `points_per_ghost` | `200` | Integer from 0 to 1000 |
| `seed` | `42` | Positive integer; seeds the first level's maze |
| `level_max_time` | `90` | Integer from 1 to 1000 seconds, applied to every level |
| `level` | Ten built-in levels | Non-empty array of objects with integer `width` and `height`, each from 4 to 35 |

Booleans are not accepted as integers. An invalid level entry becomes a 15 × 11
level. A valid list with fewer than ten entries is extended with the remaining
built-in levels; a longer list is kept as given.

The built-in dimensions, in order, are 15 × 11, 15 × 13, 17 × 13, 17 × 15,
19 × 15, 19 × 17, 21 × 17, 21 × 19, 23 × 19 and 25 × 21. The supplied
`config.json` changes level 7 to 23 × 21.

Example: a longer time limit, everything else at its default.

```json
{
    "level_max_time": 120,
    "seed": 42
}
```

The `pacgum` key suggested by the subject is accepted and ignored: dots are
placed in every reachable corridor. The power-pellet duration (5 s), the ghost
respawn delay (5 s), the player's step time (0.2 s) and the ghost step times are
engine constants, not configuration keys.

## Highscore

[HighscoreManager](shell/highscores.py) keeps a JSON array of names and scores in
the configured file, for example:

```json
[
    {"name": "Player 1", "score": 1200},
    {"name": "Player 2", "score": 800}
]
```

Scores load when the application starts. After a win or a loss, continue to the
name-entry screen and submit a name to save the result. A name has at most ten
characters made of letters, digits or spaces, and cannot be blank; the entry
screen accepts ASCII letters, digits and spaces. A score must be a non-negative
integer. Entries are sorted from highest to lowest and only the top ten are
kept. The main menu has a **High Scores** view (the hall of fame).

A local JSON file suits a small leaderboard: it needs no server or database, is
easy to inspect and travels with the game. A missing, unreadable or malformed
file prints a warning and starts with an empty list; invalid records are skipped.
A failure to save prints a warning. The containing folder must exist and be
writable. Paths are resolved from the working directory, not from the
configuration file's directory.

## Maze Generation

The game uses the assigned `mazegenerator` 2.1.0 wheel. The integration is in
[engine/adapter.py](engine/adapter.py), which calls `MazeGenerator` with:

- `size=(width, height)` from the level configuration;
- `entry_cell=(0, 0)` and `exit_cell=(width - 1, height - 1)`;
- `perfect=False`, to request a maze with loops (Pac-Man corridors);
- the seed chosen for the level.

The adapter copies the returned cells into the game's `Grid`; it never changes
the generator. `Grid` validates the dimensions, the wall values and the agreement
between neighbouring walls. Any generator failure becomes a `MazeAdapterError`,
which the application reports cleanly.

Level 1 uses the configured seed, so it is the same in every game. Later levels
take their seeds from a separate pseudorandom generator that is not tied to the
configuration seed, so they differ between games. Ghost movement uses its own
random stream and does not affect maze seeds.

The generator seals some cells to draw its "42" pattern. The engine therefore
starts the player at the centre, or at the nearest open cell when the centre is
sealed. Ghosts start in the four corners. Reachable corner cells receive power
pellets, and every other reachable cell except the player's start receives a dot,
so no pellet is ever out of reach.

To check the original package during a review, activate the environment and
reinstall the evaluator's wheel:

```bash
uv pip install --reinstall mazegenerator-00001/mazegenerator-2.1.0-py3-none-any.whl
make run
```

## Implementation

**Time and movement.** Each frame the renderer passes the elapsed time `dt` to
`Engine.dt_update`. The engine caps `dt` at 0.1 s, so a lag spike slows the game
instead of teleporting characters. Time accumulates separately for the player
(one step every 0.2 s, or 0.1 s with the speed cheat) and for the ghosts (an
interval set by the level's difficulty, doubled while they are frightened). A
step is taken each time an accumulator reaches its interval, so movement is on
the grid, one cell at a time. The renderer interpolates between the previous and
the current cell using the progress value in the snapshot.

**Player.** The player stores a wanted direction and a current direction. A key
press is remembered until the corridor allows the turn.

**Ghosts.** A chasing ghost follows a breadth-first shortest path to the player
with a probability (its accuracy) and otherwise wanders without making a U-turn.
Accuracy rises from 0.25 on the first level to 0.90 on the last, and the ghost
step time falls from 0.35 s to 0.20 s. A frightened ghost picks the move that
maximizes its path distance from the player, and may turn back when that is
safer. An eaten ghost waits five seconds and reappears in its home corner.

**Collisions.** Overlaps are checked before movement and after every individual
step. After a player step, contact is resolved before the destination pellet is
collected: entering a cell with a chasing ghost costs a life and leaves the
pellet in place, even a power pellet. A ghost that is already frightened is eaten
before the pickup. Invincibility prevents a chasing ghost from costing a life. A
single routine handles every life loss, whether from a ghost or the timer.

**Levels and progression.** A level is built completely before it replaces the
current one. Difficulty is interpolated from the level's position in the list, so
it scales with any number of levels. Winning a level keeps the score and lives and
loads the next one.

**Death animation.** When a life is lost the shell plays a short contact and
dissolve animation, using a snapshot of the moment of death, before play resumes
or the result screen appears.

## General Software Architecture

```mermaid
flowchart LR
    CLI["pac-man.py"] --> CFG["shell/config.py"]
    CLI --> R["shell/renderer.py"]
    R --> E["engine/gameengine.py"]
    R --> HS["shell/highscores.py"]
    R --> SC["shell/screens/*"]
    R --> GR["shell/rendering/*"]
    E --> G["engine/grid.py"]
    E --> C["engine/creatures.py"]
    E --> D["engine/difficulty.py"]
    E --> A["engine/adapter.py"]
    C --> B["engine/bfs.py"]
    A --> MG["mazegenerator wheel"]
    E -. "GameSnapshot" .-> GR
```

| Module / directory | Responsibility |
| --- | --- |
| `pac-man.py` | Command-line validation, configuration loading, startup, top-level error handling |
| `shell/config.py` | Configuration models, comment filtering, validation and defaults |
| `engine/adapter.py` | Interface to the external maze generator |
| `engine/grid.py`, `models.py`, `bfs.py` | Maze validation, wall movement, coordinates, directions, game states, pathfinding |
| `engine/gameengine.py` | Game state, updates, collisions, scoring, progression and cheats |
| `engine/creatures.py`, `difficulty.py` | Player and ghost behavior, respawn state, per-level difficulty |
| `engine/snapshot.py` | Read-only data passed from the game logic to the rendering |
| `shell/renderer.py` | pygame event loop and screen coordination |
| `shell/rendering/` | Maze, creatures, HUD, panels, assets, layout and animations |
| `shell/screens/` | Menu, instructions, highscores, pause, result and name-entry screens |
| `shell/highscores.py` | Leaderboard validation and JSON persistence |
| `shell/resources.py` | Asset lookup for source runs and PyInstaller bundles |
| `tests/` | Unit tests, configuration and file checks, simulations and headless interface tests |

`Renderer` owns an `Engine` during a game and a `HighscoreManager` for the
scores. `Engine` owns a `Grid`, a `Player` and four `Ghost` objects. The engine
has no pygame dependency, so the rules can be tested without a window. Screen
classes share `BaseScreen`; the creatures share the `Grid` movement API.

## Packaging and Deployment

The root `package.sh` installs the dependencies with `uv sync`, runs PyInstaller,
and creates `dist/PacMan-linux.zip`.

```bash
bash package.sh
```

The archive contains the `PacMan` executable, `_internal`, the assets,
`config.json` and this README. Extract the whole archive into a writable folder
and run from that folder:

```bash
chmod +x PacMan
./PacMan config.json
```

Keep `_internal` next to the executable. Starting without the configuration
argument prints the usage line. PyInstaller does not cross-compile, so build the
Linux package on Linux. See the
[PyInstaller manual](https://pyinstaller.org/en/stable/).

Unlisted build: **[itch.io page: https://hicham-ouzddou.itch.io/pac-man-42]** (password: pacman).

## Project Management

The project team is **moamhouc and hiouzddou**. We split the work in two layers,
following the plan of 2026-10-27: moamhouc owned the game engine, and hiouzddou
the application shell (configuration, interface, scores). Packaging and the
documents were shared.

All the evidence is in [project_management/](project_management/README.md):

- [Original work split](project_management/work_split.md): the plan of 2026-10-27.
- [Timeline, Gantt and Kanban](project_management/timeline.md): phases, commit
  milestones, plan versus actual.
- [Decisions and risks](project_management/decisions_and_risks.md): technical
  choices, alternatives, and the risk register.
- [Team organization](project_management/team_organization.md): who built what,
  commit counts and the branch workflow.
- [Blockers](project_management/blockers.md): integration problems and
  resolutions.
- [Acceptance tests](project_management/acceptance_tests.md): test cases,
  results, bugs and fixes.

## Resources

- The 42 Pac-Man subject supplied with the assignment: requirements and scope.
- [Python documentation](https://docs.python.org/3/): language, exceptions,
  JSON, dataclasses, unittest.
- [pygame-ce documentation](https://pyga.me/docs/): events, surfaces, images,
  timing.
- [uv documentation](https://docs.astral.sh/uv/): environments and dependencies.
- [PyInstaller manual](https://pyinstaller.org/en/stable/): executable packaging.
- Breadth-first search, used for the ghosts' pathfinding: any standard
  algorithms reference.

### AI usage

AI was used as an assistant, not as the author of the project. By task:

| Task | Where |
| --- | --- |
| Explaining concepts and reviewing designs | Engine design (grid, movement, ghosts, timing) |
| Reviewing code and finding bugs | Engine and shell |
| Writing and repairing tests, headless acceptance checks | `tests/` |
| Docstrings and type-hint fixes | Production code |
| Drafting and checking documentation | This README and `project_management/` |


Every AI suggestion was read, tested and checked against the subject before it
was kept, and each of us can explain the code we present.
