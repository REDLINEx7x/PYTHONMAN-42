# Acceptance Test Plan and Results

Team: **moamhouc** and **hiouzddou**. Updated **2026-12-07**.
Code reference: commit `e149f94`.

## Summary

We checked every feature the subject requires: command line, configuration,
maze generation, player, ghosts, scoring, levels, cheats, menus, highscores,
packaging and documentation. Most checks pass. Four problems are still open and
are listed in [Known issues](#known-issues): the highscore file can be lost after
a failed save, an oversized number in a score file crashes startup, the
interface clips on small screens, and the published download is not yet
verified.

| Result | Number of checks |
| --- | --- |
| PASS | 11 |
| PARTIAL (works, with a known gap) | 7 |
| FAIL | 1 |
| TO VERIFY | 1 |

## How we tested

| Method | What it covers |
| --- | --- |
| Automated unit tests (`make test`) | Game rules, configuration, scores, assets and headless interface flows, including simulations over many seeds |
| Headless interface runs | The real game loop with scripted keyboard and mouse events and no visible window |
| Static checks (`make lint`, `make lint-strict`) | flake8 and mypy with the subject's flags; 43 files |
| Manual play | Both teammates played the game by hand on Ubuntu and Arch Linux, on a laptop and a desktop, covering the features and edge cases below |
| Packaging check | Build the ZIP, extract it outside the repository and start it |

Environment: Python 3.13 and SDL dummy video and audio for the automated runs;
an earlier run used Arch Linux x86-64, Python 3.14.10, pygame-ce 2.5.8 and
PyInstaller 6.22.3. The code's syntax was checked for Python 3.10, but a
Python 3.10 runtime was not tested.

To reproduce, activate the environment and run `make lint` and `make test`.

## Results by feature

| ID | Feature | What we checked | Result |
| --- | --- | --- | --- |
| A01 | Code quality | flake8 and mypy (including `--strict`) pass on 43 files; every production class and function has a docstring | PASS |
| A02 | Command line | No argument, extra argument and missing config file all print a clear message and no traceback | PASS |
| A03 | Configuration | `#` and `//` comment lines, defaults, unknown keys, invalid values, fewer than ten levels | PARTIAL: an oversized integer in the JSON is not handled, and missing keys use defaults without a message |
| A04 | Menus | Start, High Scores, Instructions and Quit with keyboard and mouse | PASS |
| A05 | Maze and placement | 42 size and seed combinations; four corner ghosts and power pellets; level 1 is always the same, later levels differ | PASS |
| A06 | Player and collisions | No wall crossing, buffered turns, pellets, a life lost on ghost contact, contact resolved before pickup | PARTIAL: the ghost timer advances for one frame after a death, and an invincible player standing on a new power pellet is resolved late |
| A07 | Ghost behavior | All 162 combinations of ghost state and invincibility; chase, flee, reversal, respawn after 5 s | PASS |
| A08 | Pause | Timers stay frozen while paused; resume works | PASS |
| A09 | Cheats | Keys 1 to 6 and mouse clicks on the Power Panel | PASS |
| A10 | Level progression | All ten levels advance to victory, keeping score and lives | PASS |
| A11 | Victory and name entry | Final score, name validation, save and return to the menu | PASS |
| A12 | Defeat and death animation | Final-life defeat, animation timing, name entry | PARTIAL: checked headless and by hand; a review on a physical display is still pending |
| A13 | Highscore persistence | Sorting, top ten, ties, restart and reload, malformed records, missing file | PARTIAL: a 10,000-digit number in the score file crashes startup |
| A14 | Failed score save | Directory and permission errors | FAIL: a write error during saving can erase the existing leaderboard |
| A15 | Assigned maze package | Reinstalled the supplied wheel; the installed files match it | PARTIAL: the evaluator's own copy is not yet tested |
| A16 | Packaging | `package.sh` builds `PacMan-linux.zip`; integrity check; extracted game starts | PARTIAL: full play of the packaged game is not yet checked |
| A17 | Fresh installation | `uv sync --locked` in a clean environment succeeds | PASS |
| A18 | Interface at three sizes | 800×600, 1280×720 and 1920×1080 | PARTIAL: clipping and overlapping text on smaller screens |
| A19 | Published download | Free unlisted build on itch.io downloads and launches | TO VERIFY: link, hash and launch not yet recorded |
| A20 | Documentation in code | Docstring scan of 35 production files | PASS: none missing; a human read for clarity is still planned |

## Bugs found and fixed

| Bug | How it was found | Fix |
| --- | --- | --- |
| Frightened ghosts wandered instead of fleeing | Playing the game | Fleeing by path distance: `4688190` |
| Fleeing ghosts bounced and looped | Playing the game | `7799f83`, `b71879f` |
| Ghost movement looked jerky or out of step | Playing the game | Interpolation from snapshot progress: `478c46b`, `b3337de`, `5ed9fcb` |
| Invincibility did not behave correctly | Cheat testing | `034113f` |
| Death and contact animation out of sync | Playing the game | `b50d185`, `4d6ecd2`, `639e8dc`, `f148ffe` |
| Spawn or pellets inside sealed maze cells | Maze tests | Open-centre search and reachable-cell placement: `ca58b81` |
| Later levels used the fixed seed | Source review and tests | Separate random generator for later levels: `e149f94` |
| Missing docstrings (160 found) | Code scan | Added to every production file: `e149f94` |
| Packaging blocked by a missing spec and manifest | Packaging check | `package.sh` now generates the spec: `66d795d` |



