# Project Analysis, Decisions and Risks

Owners: **moamhouc and hiouzddou**. Updated **2026-12-06**.

## Project analysis

The goal is a complete Python Pac-Man game with configurable generated levels,
scoring, ghosts, persistent highscores, evaluation cheats and a downloadable build.
The main integration points are the assigned maze wheel, the engine/shell
interface, configuration and score files, and packaged resource paths.

Constraints from the supplied subject include Python 3.10+, flake8 and mypy,
type hints/docstrings, clean error handling, a JSON configuration supporting `#`
comments, an unchanged assigned generator with `perfect=False`, at least ten
levels, a top-ten leaderboard, and reproducible packaging at the repository root.
The README and this folder explain implementation and project organization.

## Original design baseline

The [October 27 work split](work_split.md) documents the layer separation,
initial responsibilities, typed-interface proposal and shared documentation.
Its pytest and MLX references are original planning choices. The current
implementation uses pygame-ce and a unittest suite in `tests/`. The current
suite discovers 109 test methods; some assumptions need alignment with the
latest configuration limits. The
[plan-versus-implementation comparison](timeline.md#original-plan-versus-implementation)
records these differences.

## Technical choices and tradeoffs

We use the following choices in the game. Dates refer to linked implementation
commits. Implementation authors are shown below. The branch workflow in
[team organization](team_organization.md#branch-workflow) records integration;
specific human decision-making agreements have not been supplied.

| Date (implementation) | Choice | Alternative / tradeoff | Rationale and implementation | Implementation author | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-11-05 | Engine independent of pygame | Put logic and graphics in one loop | Engine manages rules; pygame shell draws and sends actions. Logic can run without a visible window. | moamhouc | [5c66fd1](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/5c66fd1) |
| 2026-11-18 | GameSnapshot for rendering | Rendering reads all mutable engine fields | Frozen dataclass carries copied positions and progress. It is a presentation contract, not an access-control boundary: Renderer owns an Engine reference; list fields are not deeply immutable. | moamhouc | [5bccdfb](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/5bccdfb) |
| 2026-11-03 | Cell NamedTuple, Direction IntEnum, bitmask grid | Strings, plain tuples, explicit graph | Hashable cells suit BFS/pellet sets; direction values match generator wall bits. Grid validates symmetry and bounds. | moamhouc | [b211452](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/b211452) |
| 2026-11-04 | Shared legal-movement API | Duplicate checks per actor | Player and Ghost use Grid.can_move/open_neighbors. Grid.neighbor alone computes coordinates and does not guarantee bounds. | moamhouc | [24eaca0](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/24eaca0) |
| 2026-11-09 | Buffered wanted direction | Only turn on the keypress frame | Player keeps the turn request until an opening is reached. | moamhouc | [559d719](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/559d719) |
| 2026-11-17 | Grid steps with dt accumulators | Pixel-based game rules | Collisions remain cell-based; graphics interpolate previous/current positions. The current MAX_DT caps elapsed time to 0.1 seconds, not an unconditional one-step limit. | moamhouc | [62c9b73](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/62c9b73) |
| 2026-11-29 | BFS chase with level-dependent accuracy | Perfect chase or random-only ghosts | Small grids make BFS practical; accuracy rises from 0.25 to 0.90 and normal step time falls from 0.35 to 0.20 seconds. | moamhouc | [5358da5](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/5358da5) |
| 2026-11-26 | Frightened moves maximize path distance | Random wandering | Implements running away. Ghosts may reverse whenever safer, not only at a dead end; frightened interval is doubled. | moamhouc | [4688190](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/4688190) |
| 2026-12-03 | Fixed first seed, pseudorandom later seeds | New nondeterministic sequence per run | Level 1 uses config.seed; subsequent seeds come from _level_rng. Ghosts use _ghost_rng, so their random choices do not consume level seeds. The same config reproduces the maze sequence. | moamhouc | [f148ffe](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/f148ffe) |
| 2026-11-17 | Adapter around original wheel | Modify generator to match the game | Calls MazeGenerator with perfect=False, copies cells into Grid and wraps generation/validation errors. | moamhouc | [62c9b73](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/62c9b73) |
| 2026-11-18 | Open-center search and reachable pellets | Always use exact center and every cell | Handles sealed cells and avoids pellets in unreachable cells. | moamhouc | [ca58b81](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/ca58b81) |
| 2026-12-02 | One life-loss routine | Different collision/timeout reset paths | _lose_life captures the snapshot, decrements once and resets or ends; collision checks also run before movement and after individual steps. | hiouzddou | [b50d185](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/b50d185) |
| 2026-11-29 | Frozen difficulty profile | Handwritten ten-level table | Interpolation scales with level count. The profile computes hunters, but that value does not currently control active ghost count. | moamhouc | [5358da5](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/5358da5) |
| 2026-11-28 | Fill short level lists with defaults | Reject configuration or replace all custom levels | Retain valid configured entries and extend to ten; invalid entries use default dimensions. | hiouzddou | [1d6cfc3](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/1d6cfc3) |
| 2026-11-15 | Local JSON highscores | Database/server | Validate records and names, sort descending, retain ten; report storage errors. UI name input is ASCII; the manager's alphanumeric validation is broader. | hiouzddou | [371311f](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/371311f) |
| 2026-12-01 | Directory-based PyInstaller ZIP | Require players to install Python | Bundle dependencies/assets, retain editable config, and use .itch.toml to pass config.json. Build on the target platform. | moamhouc | [227e821](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/227e821) |

The engine uses separate level/ghost random streams. The renderer consumes
snapshot progress and implements contact/dissolve phases. InvalidInputError
inherits EngineError, and walls_here reports an out-of-bounds GridError.

## Current defense scope

Source code is fixed during the defense. Normal controls, JSON/file contents,
installation and environment behavior are in scope. Direct API experiments are
optional robustness checks and are not evidence of a defense failure. In
particular, Pygame supplies finite dt values and JSON parsing synchronizes the
timeout fields. Runtime-error injection alone does not establish a gameplay bug.

## Risk register

Likelihood and impact are qualitative: H = high, M = medium, L = low.

| Risk | Likelihood / impact | Mitigation | Owner | Current check / next action | Status / updated |
| --- | --- | --- | --- | --- | --- |
| Assigned wheel fails after reinstall | M / H | Keep interface isolated, wheel unchanged and errors wrapped | moamhouc | Fresh local-wheel gameplay check passed; repeat evaluator copy | Mitigated — local copy checked Dec 5 |
| Unreachable pellet or blocked spawn | M / H | Open-center search and reachable-cell traversal | moamhouc | Check different dimensions/seeds and corner placement | Mitigated in code; seed/dimension coverage open |
| Config/score input causes a crash | M / H | Validate bounded values and catch decoding failures | hiouzddou | Timeout overflow is prevented by the 1000-second bound; oversized JSON integers still need handling | Open — file-input cases remain Dec 6 |
| Engine/rendering state drifts | M / H | One snapshot contract; check previous positions and death timing together | Both | Event-driven flow passed; visible timing still needs review | Partial — scripted flow passed Dec 5; visual check open |
| Ghost fleeing becomes unsafe or loops | M / M | Distance-based escape and safer reversals | moamhouc | Repeat junction/dead-end and frightened-expiry cases | Mitigated in code; edge-case tests open |
| Regression expectations drift | H / H | Keep tests aligned with documented constants and run them before release | Both | Suite present: 109 methods; stale numeric-boundary assumptions remain | Open — suite alignment Dec 6 |
| Code-quality failure | M / H | Run mandatory lint and review function documentation | Both | Lint passes; all 160 missing docstrings added; no executable changes from docstrings | Automated checks pass Dec 6; human review remains |
| Resource or launch error in ZIP | M / H | Root spec/script/manifest and extraction outside repo | moamhouc | Rebuild and headless startup checked; visible package play pending | Open — spec and manifest absent; regeneration blocked |
| Final build unusable on real display | M / H | Reflow small-screen layouts and review on a physical display | hiouzddou | Clipping at 720p and overlapping panels at 800×600 confirmed in screenshots | Open — fixes and human desktop check pending |
| Hosted package differs from tested archive | M / H | Independently download/test it and record URL/hash | Both | Publication verification open | Open — hosted download pending |
| Either teammate cannot explain shared code | M / H | Walk through input, engine update, snapshot and score save together | Both | Human cross-review before defense | Open — human cross-review pending |
| Configuration changes during defense | H / H | Try missing keys, wrong types, comments, short levels and changed scores/time limits on the final build | hiouzddou | Repeat edited configuration live before defense | Partial — sampled bad inputs passed Dec 5; live walkthrough open |
| Defense scope misunderstood | M / M | Test unchanged source using gameplay, file edits and installation; explain the data flow | Both | Direct NaN input, direct Config construction and injected runtime errors are outside normal defense paths | Scope clarified Dec 6 |
| Package works only on build machine | M / H | Treat current artifact as Arch Linux x86-64; test compatible target Linux separately and build natively for other OS/architectures | moamhouc | Record target OS, architecture and library compatibility | Open — only Arch Linux x86-64 checked |
| hunters is computed but unused | H / L | Document that all four ghosts remain active; do not claim hunter-count scaling; change or remove the field only with tests | moamhouc | Explain known limitation at defense | Accepted limitation — 2026-12-05 |

## Documentation and AI ownership

See the single [AI-use disclosure](../README.md#ai-usage) for generated drafts,
documentation, persistent tests, acceptance checks and production docstrings.

See [team organization](team_organization.md) for contributions,
[timeline](timeline.md) for progress, and [acceptance tests](acceptance_tests.md)
for execution results. [Blockers](blockers.md) tracks unresolved release work.
