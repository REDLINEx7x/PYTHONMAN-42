# Acceptance Test Plan and Results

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
