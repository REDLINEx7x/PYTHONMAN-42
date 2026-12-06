# Acceptance Test Plan and Results

## Current checkout audit — 2026-12-06

This section supersedes historical status claims below for the current working
checkout. It is an audit, not a release approval. Production behavior was not
changed during this audit; the pre-existing collision-order edit was preserved.

### Work completed

- Inspected the engine, configuration, application entry point, renderer, screens,
  rendering helpers, highscores, resources, dependency files, Makefile, packaging
  script, README and project-management records.
- Repaired test discovery by adding `tests/__init__.py` and shared fixtures in
  `tests/support.py`. Three suites imported a missing `test_collisions.py`.
- Updated stale tests for the current 4–35 dimension limits, `EngineConfigError`,
  separate random streams and the documented unused `pacgum` key. Corrected a
  randomized-test assertion that incorrectly demanded collision handling for
  nonpositive time steps. These were test defects, not production bugs.
- Added persistent highscore, asset, animation, UI and collision audit tests.
  Fixed typing/formatting in the test files so repository checks can run.
- Installed the locked dependencies in a separate environment under `/tmp` using
  `uv sync --locked`; the original development environment was preserved.
- Used temporary highscore files for every destructive/file-failure test.

### Measured results

| Area | Result and limits |
| --- | --- |
| Full automated suite | **109 test methods: 99 pass; 10 contain failures/errors.** Unittest reports 7 assertion failures and 7 errors including parameterized subcases. This is NOT a passing suite. |
| Static checks | Repository flake8 and required mypy flags pass; mypy checks 43 files including tests. Production syntax compilation passes. |
| Installation | Fresh locked installation succeeds; `uv lock --check --offline` succeeds; existing environment `pip check` reports no broken requirements. |
| Maze/engine | 64 seeded action simulations, six complete two-level collection playthroughs, independent shortest-path comparisons on all 16 small layouts, and all 162 combinations of four ghost states/invincibility pass. Normal-ghost collision before supergum pickup passes. |
| Generated placement | 42 size/seed cases pass, including 4×4, 4×35, 35×4, 35×35 and all built-in sizes. Four ghosts, four corner supergums, disjoint pellets and an empty player spawn verified. |
| Application | Real headless startup, keyboard and mouse menu navigation, all movement mappings, pause/resume, all mouse cheats, ten-level advancement, victory/defeat-to-name-entry, validation, save/reload and exit pass. |
| Animation | Movement interpolation, teleport handling, dissolve timing, timeout death and ghost-contact deaths with/without freeze pass. |
| Assets/resources | All 29 PNG files decode; source and simulated frozen resource paths pass. |
| Scores | Validation, sorting, top ten, ties, repeat loads, normal persistence, malformed records, missing files, invalid UTF-8 and permission-error handling pass. Failure preservation and oversized numbers do not. |
| Visual inspection | Captured all main views at 800×600, 1280×720 and 1920×1080; inspected selected captures. Confirmed clipping/overlap at smaller sizes. Not a full human desktop playthrough. |
| Packaging | `bash -n package.sh` passes, but a current package cannot be built because `pac-man.spec` and `.itch.toml` are missing. Did not run the script's destructive cleanup or restore a stash. |

Standard-library trace measured line execution, not branch coverage: configuration
and highscores 100%, engine core 99%, renderer 86%, game renderer 88%, highscores
screen 76%. All executable production modules were exercised; `ghosts_chase.py`
and package initializers contain no executable game behavior. Subprocess and
separate visual probes are not included in those percentages. Executed lines can
still be wrong, as the failing tests demonstrate.

### Confirmed fixes needed, in priority order

1. **Release build blocked:** restore/recreate the missing specification and
   itch manifest, then build and test a newly extracted archive. `package.sh`
   currently assumes both exist and deletes build outputs before checking them.
2. **Leaderboard data-loss risk:** `HighscoreManager.save()` opens the destination
   with `"w"` before serialization finishes. Injecting an `OSError` during the
   write leaves the existing leaderboard empty. Use a temporary file and atomic
   replacement. Return/report save failure to the name-entry UI, which currently
   returns to the menu after the console warning.
3. **Invalid-data crashes:** a 401-digit `level_max_time` raises `OverflowError`
   converting to float; a 10,000-digit integer in a highscore file raises an
   uncaught `ValueError` during startup. Oversized JSON integers and embedded-NUL
   paths also escape `ConfigLoader.load()` instead of using defaults. The CLI
   catches configuration `ValueError`, but not the timeout overflow or highscore
   startup failure. Add finite/range validation and appropriate parse handling.
4. **UI does not fit smaller displays:** the instructions panel extends to y=895,
   clipping on a 720-high screen. The leaderboard bottom extends below 720 and
   its back instruction overlaps content. At 800×600 the ghost radar text overlaps
   and power-panel labels are clipped; the menu footer crosses the menu choices.
   Scale/reflow layout and fonts or enforce/document a supported minimum size.
5. **Engine tick after death:** a fatal player move resets accumulators but
   `dt_update()` continues and adds the same frame's dt to the ghost accumulator.
   The regression observes 0.1 instead of the reset value 0.0. Stop the tick when
   a player move loses a life.
6. **Invincibility plus occupied supergum:** the ghost becomes frightened but is
   not eaten in the pickup tick. Resolve the newly edible overlap immediately
   after activation without reversing lethal-collision-before-pickup ordering.
7. **Nonfinite dt accepted:** `NaN` can zero the timer and cost a life; infinities
   are accepted/ignored inconsistently. Reject nonfinite values without mutation.
8. **Duplicate timeout fields diverge:** `Config(level_max_time=123)` still gives
   `level_timeout == 90.0`; changing the former later has the same issue. JSON
   parsing synchronizes them, direct construction does not. Use one source of
   truth or synchronize construction and updates.
9. **Runtime error handling gap:** display/asset `OSError` and `pygame.error` are
   handled during Renderer construction, but injected failures during `run()`
   escape with tracebacks. Cleanup still runs. Extend handling around runtime
   operations that can raise these expected environmental errors.

### Finish or decide before release

- Update README claims that no tests exist and that supergums precede destination
  collisions. Update the acceptance matrix, Kanban and AI-use statement to reflect
  the actual submitted tests/code rather than historical revision claims.
- Add missing production docstrings: AST inspection finds **160 classes/functions**
  without one. Passing flake8/mypy does not establish this documentation rule.
- Decide whether subsequent levels must differ across new games. The separate
  maze RNG is seeded with the fixed config seed, so level 2 repeats across new
  games with identical settings; reproduced directly and documented in README.
- Implement or remove the unused `pacgum` setting and `DifficultyProfile.hunters`.
  The empty `ghosts_chase.py` and no-op movement-animation reset are cleanup items,
  not demonstrated runtime failures (interpolation is currently stateless).
- Profile large-maze frightened AI on target hardware. A local 35×35 sample of
  30 ghost updates averaged 22.56 ms, maximum 26.28 ms; these occasional updates
  exceed a 60-FPS frame budget, but are not a universal performance benchmark.
- Keep the new tests in the submitted repository; they currently appear as
  untracked files. Rerun all checks after fixing the recorded failures.
- Still unverified: full physical-display/mouse/high-DPI playthrough, packaged
  executable and final downloaded artifact, published game-page access, Python
  3.10 compatibility and other operating systems, and the evaluator's separately
  supplied maze wheel. The local wheel's archive integrity passes; that does not
  validate an independently supplied copy.

Reproduce the suite with `make test` (or
`.venv/bin/python -m unittest discover -s tests -v`) and static checks with
`make lint` after activating the environment. The deliberate failing assertions
remain as regression targets; none have been marked as expected failures.

---

## Historical acceptance record


Owners: **moamhouc and hiouzddou**. Updated **2026-12-05**.

PASS means the stated scope passed; PARTIAL means additional checks remain;
OPEN means not executed.

## Tested version and method

- Source base: pushed `main` commit [7a7c5e1](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/7a7c5e10ba7d6e5aba6bc156bba603385551268d).
  Earlier package checks used temporarily restored packaging inputs; those
  inputs are currently absent. Documentation changes do not alter game logic.
- Automated-run environment: Arch Linux x86-64, Python 3.14.10, pygame-ce 2.5.8,
  PyInstaller 6.22.3.
- Automated execution date: **2026-12-05**.
- Automated tester: **AI-assisted checks**.
- Gameplay checks used SDL dummy video/audio drivers, scripted pygame KEYDOWN
  events through `Renderer.run`, and direct assertions on state. A temporary
  score file protected the repository leaderboard. A new Python process checked
  saved scores independently.

## Acceptance matrix

| ID | Feature / procedure | Expected result | Observed result | Status |
| --- | --- | --- | --- | --- |
| A01 | Required flake8/mypy: `make lint` with .venv/bin on PATH | No errors | PASS; mypy checked 35 source files | PASS |
| A02 | CLI: no argument, extra argument, missing config | Clear usage/error, no traceback | All three cases behaved as expected | PASS |
| A03 | Config: # and // full-line comments, malformed JSON, invalid lives/seed/time/dimensions, unknown keys | Parse supported comments, warn/default invalid values, ignore unknown keys, keep at least ten levels | All tested cases passed | PASS |
| A04 | Instructions/highscore menu navigation, return and start game | Correct screen transitions | Scripted Up/Down/Enter/Esc flow passed | PASS — automated |
| A05 | Two engines with same seed; actor/pellet placement | Identical first grid; four ghosts and four corner power pellets | Assertions passed for default configuration; all ten levels rendered | PARTIAL — test other sizes/seeds and inspect HUD |
| A06 | Player walls, buffered turns, normal pellets and ghost collision ordering | No wall crossing; correct movement, points and single-life loss | Implementation inspected; no persistent regression suite currently available | OPEN — execute cases and record results |
| A07 | Chase/flee, safer reversal, eaten respawn, power expiry and simultaneous collisions | Ghost state/score follow rules; reverse when safer, not only at dead ends | Current behavior reviewed in code; edge cases not established by the menu smoke test | OPEN |
| A08 | Pause/resume using P | Paused timer unchanged; resume returns PLAYING | Scripted events and timer assertions passed | PASS — automated |
| A09 | Cheat keys 1,2,3,5,6 | Toggle invincibility/freeze/speed, add life, reset flags and excess lives | State assertions passed | PASS — keyboard path |
| A10 | Ten presses of cheat 4 | Advance ten levels and reach victory | All level transitions and victory passed | PASS — automated |
| A11 | Victory/result/name/menu, blank name and punctuation | Prompt after result; invalid input rejected; valid submission returns to menu | Blank name rejected, punctuation filtered; A1 saved and returned to menu | PASS — automated |
| A12 | Final-life timeout, defeat/result/name/menu | GAME_OVER with final score/name entry and menu return | Passed; animation reset directly to advance the check without a timed visual wait | PARTIAL — visible death timing |
| A13 | Empty scores; save, restart in a fresh interpreter; top ten and malformed records | Scores persist; sorted top ten; invalid entries skipped | A1/B reloaded in a fresh process; top ten and malformed-entry cases passed | PASS — automated |
| A14 | Highscore save to a directory path | Clear warning, no traceback | Directory-as-file failure handled | PASS; permission-denied case remains |
| A15 | Reinstall bundled original maze wheel in isolated venv and repeat gameplay smoke | Import that installation and retain working integration | mazegenerator 2.1.0 loaded from isolated environment; same smoke flow passed | PASS — local original copy |
| A16 | Regenerate ZIP, CRC, extraction outside repo, CLI and menu launch | Complete archive and working standalone startup | Historical build/CRC/CLI/four-second startup passed with temporary restored inputs; current spec/manifest absent | PARTIAL — historical startup; current rebuild blocked |
| A17 | Clean README installation and default make run | New user can install and launch | uv is unavailable in this shell; checked existing environment only | OPEN |
| A18 | Desktop mouse/keyboard, HUD, layout, ghost panels, animation and all views | Visible, usable UI and correct timing | No case-specific human visual result recorded for this commit | OPEN |
| A19 | Evaluator's independently supplied wheel and published Itch.io download | Same behavior and working free unlisted download | No independent wheel copy or verified game-page URL recorded | OPEN |
| A20 | Production class/function docstring inspection | Purpose and behavior documented in each function/class | AST scan found 160 production classes/functions without docstrings; lint does not check this requirement | OPEN |

## Commands and artifacts

```bash
source .venv/bin/activate
make lint
python -m unittest discover -s tests
bash -n package.sh
PYINSTALLER_CONFIG_DIR=/tmp/pythonman-pyinstaller bash package.sh
```

Local unittest discovery on 2026-12-05 reported **0 tests** and exited with code 5. This is
not a passing suite. Existing historical unittest cases were removed in
`7a7c5e1`; re-establish permanent cases before treating smoke checks as regression
coverage. The matrix records only cases actually exercised against current code.

For A15, an isolated temporary venv installed the unchanged local wheel with
`pip install --no-index --no-deps --force-reinstall`. Its interpreter imported
its own maze installation and used pygame from the development environment.
The working maze installation was not replaced.

For A16, the executable ran from a temporary extracted folder. The check stopped
it after four seconds; no traceback or startup error was emitted. This does not
establish visual correctness or full gameplay in the packaged executable.

Artifact: `dist/pac-man.zip`. SHA-256 from this run:

```text
d7e13d2d7925f74f9646024cf0fe4b2d2f917d144519ee31e117928a6c23dcf4
```

Current packaging state: **pac-man.spec and .itch.toml are absent; package
regeneration is blocked**. The historical A16 result does not close this task.
Recover and include the inputs, then record the final commit and fresh package
result under [blockers](blockers.md).

## Bugs and fixes tied to commits

| Issue recorded in development | Fix / evidence | Follow-up |
| --- | --- | --- |
| Frightened ghosts wandered rather than fleeing | `4688190` introduces fleeing work | Exercise chase/flee transitions and safer reversals in A07 |
| Fleeing/bouncing movement needed correction | `7799f83`, `b71879f` | Check junctions and dead ends in A07 |
| Ghost visual movement mismatch | `478c46b`, `b3337de`, `5ed9fcb` | Inspect interpolation in A18 |
| Invincibility bug | `034113f` | Cheat state checked; repeat collision-specific behavior |
| Visual death/contact synchronization | `b50d185`, `4d6ecd2`, `639e8dc`, `f148ffe` | Visible collision, frozen ghosts and dissolve timing in A12/A18 |
| Missing packaging inputs after cleanup | Temporary restore supported an earlier build; inputs currently absent | Recover permanent inputs, rebuild and complete visible/download checks |
