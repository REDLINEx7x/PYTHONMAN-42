# Acceptance Test Plan and Results

## Subject v1.4 compliance review — 2026-12-06

Source of requirements: [pacman_subject.md](../pacman_subject.md), supplied for
this review. This section supersedes older readiness claims below, especially
claims that later maze seeds repeat or that packaging cannot run without an
existing spec/itch manifest. Application source was not changed in this review.
The build was executed in a temporary copy, not in the working repository.

**Status key:** PASS = inspected implementation and/or observed check supports the
requirement; PARTIAL = implemented with a demonstrated gap or limited validation;
VERIFY = needs human/external evidence; INFO = explanatory or optional text, not
an additional mandatory feature. PASS is scoped to the evidence listed and is
not a guarantee for every platform, input, or execution path.

### Fresh validation evidence

- Required `make lint` and optional `make lint-strict` both pass: 43 files checked.
- All 35 production Python files parse with Python 3.10 grammar. Runtime tests
  used Python 3.13; a Python 3.10 runtime itself was not tested.
- All production classes/functions have docstrings; no missing definitions found.
- Current suite: 109 test methods, 99 passing and 10 with failures/errors.
  Parameterized cases produce 12 assertion failures and 6 errors. This includes
  stale numeric-limit expectations, direct API probes and synthetic runtime
  exceptions; it is not a count of ten subject violations.
- Current package script completed successfully in a temporary copy. It installs
  dependencies, generates `PacMan.spec` with PyInstaller, and produces
  `dist/PacMan-linux.zip`. ZIP integrity passed after extraction outside the repo.
- Extracted `PacMan/PacMan`: no-argument usage and missing-config handling pass;
  with `config.json`, dummy-display startup remained alive for four seconds with
  no traceback. The process was then deliberately terminated. Full packaged
  gameplay, physical-display behavior and platform launching remain unverified.
- Artifact SHA-256:
  `a98709b3a857d2845a1e139ef31077c2d278b319b091c469148be9fc93c0e763`.
  This identifies the temporary audit build, not a published release.
- Same seed/config produced identical first mazes; a sampled second level differed
  between two new engines. Source confirms later seeds use `random.Random()`
  without the fixed configuration seed.
- Installed maze-package Python files exactly match the supplied wheel's Python
  files. Assignment provenance and the evaluator's separately supplied wheel
  require human confirmation.
- A real startup using a temporary highscore JSON with a 10,000-digit integer
  exited with a `ValueError` traceback. No application source was changed to
  reproduce this failure.

### I–II: introduction and AI instructions

| Requirement / instruction | Status | Evidence or remaining action |
| --- | --- | --- |
| I: Pac-Man background and historical examples | INFO | Context, not requirements to recreate all original arcade details or its kill screen. |
| II: use AI critically, reflect on outputs, understand and take responsibility for submitted work | VERIFY | AI-use disclosure exists; understanding and responsibility cannot be established by automated checks. Both teammates must explain their code. |
| II: seek peer review and consider AI's limitations | VERIFY | Project documents describe a review process; an AI audit is not proof of human review. |
| II: prompting, computational thinking, reasoning and professional communication outcomes | VERIFY | Learning outcomes assessed by discussion; not measurable as code feature checks. The chapter's good/bad examples are guidance, not extra software requirements. |

### III: common instructions

| ID / requirement | Status | Evidence or remaining action |
| --- | --- | --- |
| III.1: Python 3.10 or later | PASS | Python project; `requires-python >=3.10`; 3.10 grammar check and 3.13 execution pass. Other runtimes unverified. |
| III.1: flake8 standard | PASS | Repository flake8 passes through `make lint`. |
| III.1: graceful exceptions; no unhandled review-time crashes | PARTIAL | Normal CLI/config/generator/file errors handled. Oversized integer in a score file causes a real startup traceback; see V.5. |
| III.1: resource management and context managers | PASS | File I/O uses `with`; entry point calls `pygame.quit()` in `finally` after renderer startup. No network connections in game logic. Not a long-duration leak proof. |
| III.1: type hints and required mypy flags | PASS | Required mypy and optional strict mode pass over 43 files. |
| III.1: class/function docstrings documenting purpose and interfaces | PASS | Every production definition has a docstring; signatures carry parameter/return types. Human review of clarity remains useful; presence is not proof of semantic correctness. |
| III.2: install target | PASS | `uv sync`; current packaging run exercised dependency installation in a temporary environment. |
| III.2: run target | PASS | `uv run python pac-man.py $(FILE)` with config argument. Source/headless startup verified. |
| III.2: debug target | PASS | Uses `python -m pdb` with script/config; command inspected. No interactive debugger session claimed. |
| III.2: clean target | PASS | Removes bytecode/cache directories; inspected, not executed destructively against the working checkout. |
| III.2: lint target and specified flags | PASS | Target includes flake8 and all required mypy flags; executed successfully. |
| III.2: optional lint-strict | PASS | Target present and executed successfully. |
| III.3: test programs and edge cases | PASS | Unittest suite present, with remaining failures explicitly recorded. Subject says tests are not submitted or graded; test count is development evidence, not a graded feature. |
| III.3: .gitignore excluding Python artifacts | PASS | Excludes virtual environments and `__pycache__`, plus build/dist outputs. |
| III.3: recommended virtual environment | PASS | Development and temporary build use isolated environments. |

### IV: mandatory architecture and end-to-end application

| Requirement | Status | Evidence or remaining action |
| --- | --- | --- |
| Complete Python game using OOP and a simple graphical library | PASS | Engine/actor/screen classes with pygame-ce; pygame meets “MLX or similar.” |
| Modular, reusable architecture | PASS | Separate engine, adapter, configuration, renderer, screen and persistence modules. |
| JSON configuration with comments | PASS | Supported in `ConfigLoader`; full-line # and optional // comments. |
| Robust no-crash handling | PARTIAL | See III.1/V.3/V.5; malformed leaderboard number remains a real file-input failure. |
| External A-Maze-ing integration | PASS | Adapter calls supplied external package, not an in-project maze generator. |
| Persistent highscores | PARTIAL | Normal save/reload works; malformed-number and interrupted-save robustness remain. |
| Polished main/game/result UI | PARTIAL | All views and flows work headlessly; earlier screenshots show small-screen clipping/overlap. |
| Evaluation cheat mode | PASS | Keyboard and mouse activation work; see VI.5. |
| Gaming-platform deployment | VERIFY | No verified game-page/download URL or platform launch evidence supplied. Do not infer absence of a publication from missing evidence. |
| Main menu → game → win/lose → name → main menu | PASS | Headless event-driven victory/defeat/name/save/menu tests pass. |

### V: detailed specifications

| ID / requirement | Status | Evidence or remaining action |
| --- | --- | --- |
| V.1: `python3 pac-man.py config.json`; exactly one config argument | PASS | Argument count enforced; missing/extra arguments print usage. JSON content is parsed regardless of filename. Subject does not specify an exit status or a mandatory filename. |
| V.1: clean missing-file/invalid-value/missing-key handling | PARTIAL | Missing file prints an error; ordinary invalid settings default. Missing keys default silently rather than logging the message required by V.3. |
| V.2: JSON object, ignore full lines starting with # | PASS | Tests cover comments, indentation, CRLF and malformed JSON; // full-line comments also supported. Inline comments are optional and unsupported. |
| V.2: document keys and robust defaults | PASS | README lists filenames, lives, rewards, seed, timeout and level dimensions/defaults. Current caps are documented. |
| V.2: suggested key names/counts | INFO | Names and structure are explicitly indicative. A configurable pellet count is not mandatory. `pacgum` is accepted but unused and disclosed; changing/removing it is cleanup, not automatically a subject failure. |
| V.3: invalid values → safe defaults, message, continue | PARTIAL | Type/range checks warn and fall back, including huge timeout values above 1000. Oversized JSON integer decoding raises ValueError before per-field validation; main prints an error and exits instead of continuing with defaults. |
| V.3: missing values → defaults and message | PARTIAL | `ConfigLoader.parse({})` returns the defaults and ten levels but emits no message. Behavior is safe; literal missing-key logging is absent. |
| V.3: ignore unknown keys | PASS | Unknown keys leave configuration unchanged; tested. |
| V.3: defense config edits | PASS | Normal lives/time/reward/seed/dimension changes supported with explicit ranges. Not every arbitrary JSON file is safe, as above. |
| V.4: assigned other-group generator, unmodified | PASS / VERIFY | Installed Python files match the bundled wheel; no replacement generator in engine. Confirm that this is the assigned group's wheel. |
| V.4: adapt loader to package API; tolerate reinstallation | PASS | Adapter uses MazeGenerator API; fresh temporary install/build uses the local original wheel. Evaluator's independent copy still needs its own replay. |
| V.4: PERFECT false | PASS | `_generate_grid` passes `perfect=False`. |
| V.4: clean generator errors | PASS | Exceptions wrapped in MazeAdapterError, an EngineError caught by entry point. Failure-path tests pass. |
| V.5: stored persistence and README explanation | PASS | Configurable JSON path; design and path semantics documented. |
| V.5: robust missing/invalid/unreadable files | PARTIAL | Missing file, ordinary malformed JSON, wrong root type, invalid records, UTF-8 and permission cases handled. A 10,000-digit numeric score produces an uncaught ValueError at startup in tested Python. |
| V.5: names max 10, alphanumeric/spaces | PASS | Manager validates length/content; UI filters input, permits spaces and limits to 10; blanks rejected. Unicode alphanumeric is allowed by the manager, ASCII input by UI; subject does not mandate Unicode input. |
| V.5: nonnegative integer scores | PASS | Validation rejects negatives, floats, strings and booleans; normal zero/positive scores accepted. |
| V.5: top ten with names and scores | PASS | Descending sort, truncation, ties and repeated loads tested. |
| V.5: load at start and save at game end | PARTIAL | Loads at application startup; saves on name submission after win/loss. A storage error prints a warning but UI returns to menu; a failure after truncating the file can erase previous scores. |
| V.5: name entry for win and lose | PASS | Both result flows lead to validated name entry. |
| V.5: highscore display accessible from main menu | PASS | View Highscores opens the top-ten screen; subject also explicitly lists this submenu under VI.8. |

### VI: gameplay

| ID / requirement | Status | Evidence or remaining action |
| --- | --- | --- |
| VI.1: generated walls/corridors | PASS | External generator plus validated Grid; generated dimensions and placement tested. |
| VI.1: fixed first seed, randomly generated later levels | PASS | Level 1 uses config.seed; later seeds come from independently initialized `random.Random()`. Fresh sample verifies fixed first/random second behavior. Randomness does not imply guaranteed unique mazes. |
| VI.1/VI.4: pacgums in most corridors | PASS | Places dots in reachable cells except player spawn and corner power-pellet cells. |
| VI.1/VI.4: larger super-pacgums at four corners | PASS | Four reachable corners populated; renderer uses radius 7 vs radius 3 for regular dots. Earlier 42 size/seed placement cases pass. |
| VI.1: four ghosts, one per corner | PASS | Four Ghost objects use grid corners; placement tests pass. |
| VI.1/VI.2: player starts/respawns in middle | PASS with fallback | Default seeds 1, 42 and 999 start at the exact center; reset returns to that spawn. If the generator seals the center, implementation uses the nearest open cell. This is a practical fallback, not literal center for every possible generated maze. |
| VI.2: movement through corridors, never walls | PASS | Shared can_move/open_neighbors validate movement; exhaustive small-grid/path cases pass. |
| VI.2: four directions via arrows or WASD | PASS | All eight key mappings exercised; buffered turns supported. |
| VI.2: starts with three lives | PASS | Default Config and supplied JSON use three. Configurable overrides are consistent with the suggested lives key. |
| VI.2: dangerous contact loses a life | PASS | Collision checks before movement and after actor steps; chasing-ghost supergum collision correctly costs a life before pickup. |
| VI.2: game over at zero lives | PASS | Engine GAME_OVER and UI result/name flow tested. |
| VI.2: level won when all pellets eaten | PASS | Requires both regular and power-pellet sets empty. This treats super-pacgums as collectibles too. |
| VI.2: game won after all levels | PASS | Last-level completion changes to GAME_WON; ten-level flow tested. |
| VI.2/VI.4/VI.6: regular pellet awards X | PASS | Removes once and adds configured points. |
| VI.2/VI.4/VI.6: power pellet awards Y and temporary edibility | PASS | Adds configured points and five-second frightened timer; eaten ghosts not revived by pickup. |
| VI.2/VI.6: edible ghost awards Z | PASS | Frightened overlap awards points and changes to EATEN, avoiding repeat scoring. |
| VI.3: autonomous movement through corridors | PASS | Timed ghost steps respect grid movement rules. |
| VI.3: chase while not edible; behavior choice allowed | PASS | BFS toward player mixed with random movement; subject explicitly permits choosing chase behavior. |
| VI.3: flee while edible | PASS | Chooses moves maximizing path distance, reversing when safer; dead-end/flee tests pass. Invincibility intentionally permits wandering as a cheat. |
| VI.3: eaten ghosts respawn at corner after delay | PASS | Five-second countdown returns home; respawn/edibility boundary tests pass. |
| VI.5: useful evaluation cheats | PASS | Keys 1–6 and mouse rows work during active play. Specific features below are suggestions, but all are implemented. |
| VI.5: invincibility | PASS | Prevents chasing-ghost life loss; timeout remains separate. |
| VI.5: skip level | PASS | Clears pellets and enters completion; renderer advances or shows victory. |
| VI.5: freeze ghosts | PASS | Stops movement, preserves collision/respawn/timer handling. |
| VI.5: extra lives | PASS | Adds a life up to nine; not required to override arbitrary higher configured lives. |
| VI.5: speed boost | PASS | Halves player step duration; movement tests pass. |
| VI.5: other useful features | INFO | Reset cheats provided; no other specific cheat is mandated. |
| VI.6: score never decreases | PASS | Score changes are additions and persists between levels; randomized invariant checks pass. Configured zero rewards are allowed by the parser. |
| VI.7: at least ten levels | PASS | Default/supplied config has ten; parsed short lists padded to ten. |
| VI.7: per-level time limit | PASS | Configured level timeout counts down during play and resets per level. |
| VI.7: chosen timeout consequence | PASS | Costs one life and resets actors/time if lives remain; permitted by subject. |
| VI.7: advance on completion, retain score/lives | PASS | continue_game/load_level preserve both counters; tested. |
| VI.7: end after last level or last life | PASS | Both terminal states and result flows implemented/tested. |
| VI.7: pause and resume | PASS | P toggles state; no engine/respawn/countdown advancement while paused. |
| VI.7: final score and name entry for either ending | PASS | Result screen and subsequent entry view show final score. |
| VI.7: return to main menu after ending | PASS | Returns following score submission; name-entry Esc also returns. |

Collision ordering on a supergum is not explicitly specified by this subject.
The implemented collision-first behavior is the user's chosen rule and is not a
subject violation. The one-frame ghost-accumulator reset discrepancy and delayed
invincible/power-pellet overlap are minor behavior concerns, not evidence that
the subject's basic collision/scoring rules are absent.

### VI.8: required UI views and information

| Requirement | Status | Evidence or remaining action |
| --- | --- | --- |
| Main-menu Start Game | PASS | Creates fresh engine and enters playing. |
| Main-menu View Highscores, top ten names/scores | PASS | Navigation and sorted score screen tested. |
| Main-menu Instructions with rules/controls | PARTIAL | Content exists, but the fixed-height panel clips at 1280×720. |
| Main-menu Exit | PASS | Quit option, Esc and window close end loop; entry point cleans up. |
| Always-visible gameplay score, lives, level and time | PASS / PARTIAL | HUD draws all four every game frame; full UI readability across displays remains limited by layout issues. |
| Pause resume control | PASS | P resumes; pause overlay explains it. Clickable pause buttons are not explicitly required. |
| Pause return-to-menu control | PASS | Esc returns to main menu. |
| Game-over final score and highscore-name prompt | PASS | Result shows score and Continue, followed by name entry. |
| Victory final score, congratulation and name prompt | PASS | Victory text and final score, followed by name entry. |
| Overall polished graphical interface (IV) | PARTIAL | At 800×600 radar labels overlap and power labels clip. At 720p leaderboard/footer placement overlaps. Physical-display validation still required. |

### VII: packaging and platform delivery

| Requirement | Status | Evidence or remaining action |
| --- | --- | --- |
| Installable/launchable free unlisted/private build on a public platform | VERIFY | Local package now builds; no verified platform page/download/Play action supplied. |
| Fully functional packaged game | PARTIAL | Build, CRC, extracted CLI and four-second startup pass. Full packaged gameplay and target-machine testing remain. |
| Minimal in-package controls/options/configuration instructions | PARTIAL | README is included and contains controls/configuration. Its packaging instructions still name `pac-man` and the old ZIP/spec/manifest workflow; actual executable is `PacMan` and ZIP is `PacMan-linux.zip`. INSTRUCTIONS.txt is not copied and also names the old executable. Correct the packaged launch instructions. |
| Full source and packaging script/spec in repository root | PASS for working tree | Source and root `package.sh` exist; current script generates its spec automatically. Subject does not demand a prewritten spec or a specifically named `.itch.toml`. Ensure the actual final source changes are committed/pushed. |
| Ability to regenerate during review | PASS locally | Actual `bash package.sh` completed in a temporary source copy. Dependency access and installed system/build tools are still environment prerequisites. |

A platform launch configuration or wrapper supplying `config.json` may be needed
for the platform's Play button. A `.itch.toml` file is one solution, not a named
subject requirement. Running the executable with no arguments currently prints
usage and exits, as expected from the CLI contract.

### VIII–IX: management and README

| Requirement | Status | Evidence or remaining action |
| --- | --- | --- |
| VIII: structured process evidence in dedicated subdirectory | PASS | project_management/ contains work split, timeline, decisions/risks, team organization, blockers and acceptance results. |
| VIII examples: timeline/Gantt/Kanban and actual-versus-plan progress | PASS / PARTIAL | All present; current seed/build status in older records is stale after recent source changes. Examples are not separate mandatory document filenames. |
| VIII examples: project choices, risk analysis and mitigation | PASS | decisions_and_risks.md covers architecture and risks; readiness entries need synchronization with this review. |
| VIII examples: team roles/contributions/decisions/issues | PASS / VERIFY | work_split.md/team_organization.md and commit references present; actual human agreements/reviews need team confirmation. |
| VIII examples: acceptance features/bugs/fixes and blockers | PASS | Acceptance reports and blockers exist, with historical status separated; latest compliance evidence is this matrix. |
| IX: README at root, English, exact italicized first-line attribution | PASS | Required first line names moamhouc and hiouzddou; document is in English. |
| IX: Description | PASS | Game purpose and overview present. |
| IX: Instructions: install/compile/run | PARTIAL | Source installation/run documented correctly. Packaged executable/build names and workflow are outdated. |
| IX: Resources and specific AI-use disclosure | PASS | References and AI-assisted review/test/docstring tasks disclosed. |
| IX: Configuration structure and defaults | PASS | Keys, comments, ranges, defaults and level dimensions documented. |
| IX: Highscore behavior and storage rationale | PASS | JSON choice, validation, sorting, paths and submission explained. |
| IX: Maze Generation and external package integration | PARTIAL | Adapter/API documented, but README still says later RNG is initialized with the fixed seed and repeats. Current code uses random.Random() and does not repeat a fixed sequence. |
| IX: Implementation technical summary | PASS | Discrete movement, BFS, snapshots, scoring, timing and collision-first pickup behavior described. |
| IX: General Software Architecture | PASS | Engine/shell/modules and data flow documented. |
| IX: Project Management overview and directory link | PASS | Present and linked. |

### X: submission and review

| Requirement | Status | Evidence or remaining action |
| --- | --- | --- |
| Submit in Git repository; only repository work reviewed; filenames correct | VERIFY | Working tree has uncommitted changes and the subject file is untracked. Ensure intended source/docs/build script are included in the final pushed revision. Temporary audit ZIP is not automatically a submission. Tests are development-only according to III.3. |
| Possible brief code modification during review | VERIFY | The supplied Chapter X explicitly says this may be requested. Prepare to explain and make a small change if your evaluator asks; the chapter does not guarantee such a task. This is separate from testing ordinary user/file inputs. |

### Priorities based on the actual subject

1. Fix the file-reachable oversized-integer leaderboard crash (III.1, IV, V.5).
   Make malformed configuration decoding fall back and continue where V.3 asks.
2. Preserve existing scores on write failure and make failure visible at submission
   (V.5 robustness); the disk-full path was fault-injected, not observed in normal
   play, so distinguish it from the directly reproduced startup crash.
3. Correct small-screen clipping/readability and inspect the real display (IV,
   VI.8). The subject specifies no exact minimum resolution.
4. Update README seed behavior and actual package launch/build instructions, then
   rebuild so the corrected instructions are inside the ZIP (VII, IX).
5. Verify the free private/unlisted platform build, its download and launch path,
   and a complete packaged playthrough (IV, VII).
6. Add a clear missing-value/default diagnostic if following V.3's logging clause
   literally. Align stale numeric tests; do not misclassify safe new upper bounds
   as application failures.
7. Finalize/push the intended repository contents and complete human understanding,
   peer review and preparation for the possible Chapter X modification task.

Not mandatory features: a configured number of pacgums, hunter-count difficulty,
particular random ghost personalities, inline JSON comments, a particular manifest
filename, strict-mode success (although it passes), or guaranteed distinct random
mazes. Direct NaN injection, direct Config construction and artificial runtime
exceptions are not normal gameplay/configuration reproductions and are not listed
as demonstrated defense failures here.

---


<a id="latest-documentation-and-validation-status--2026-12-06"></a>

## Earlier documentation and validation status — 2026-12-06

This was the status at the documentation update; the subject review above now
supersedes it. The earlier audits below are historical evidence,
not proof that the latest working tree passes. Defense scope assumes unchanged
source code: evaluation uses configuration/highscore files, gameplay input,
installation and the runtime environment.

### Completed in this update

- Added all 160 missing production class/function docstrings, including nested
  drawing helpers. An AST scan now finds zero missing across the 35 production
  Python files. Existing docstrings were retained.
- Updated README collision ordering, test instructions, configuration limits and
  AI disclosure, and refreshed the project status, risk register and release board.
- Compared executable ASTs before/after with docstrings removed. The only
  executable differences were the concurrent user timing edits listed below;
  the docstring additions themselves do not change game logic.
- Preserved existing timing settings and user changes, including score data.

### Current test status and limits

The current constants are `MAX_DT = 0.1` and `PLAYER_INTERVAL = 0.2`. During
this documentation task they changed from 0.2/0.3 back to 0.1/0.2; those user
edits were preserved. JSON parsing now accepts lives 1–100, reward values
0–1000 and level time 1–1000. The numeric validation matrix still expects
uncapped positive integers and needs alignment with these limits.

The latest run discovers **109 test methods**: **99 pass; 10 contain
failures/errors**. Unittest reports **12 assertion failures and 6 errors**,
including parameterized subcases. The initial run with the previous timing
values reported 91 passing methods; that difference is attributable to the
timing edits, not the docstrings. `make lint` passes, including mypy on 43 files.
The regression suite is still not fully passing.

| Classification | Current interpretation / next action |
| --- | --- |
| Collision behavior | The engine checks contact before destination pickups. A dangerous ghost on a supergum costs a life and leaves the pellet there; already frightened ghosts remain edible. The regression for this collision passes with the current timing constants. |
| Stale tests | Align the numeric validation matrix with the current maximum values. Keep movement tests tied to the documented constants when those settings change. |
| Resolved by existing code changes | Huge timeout integers above 1000 fall back to the default before float conversion. The previous timeout-overflow reproduction no longer fails. This update did not implement that fix. |
| File-reachable robustness | Oversized JSON integers still escape configuration/highscore parsing. In the tested Python environment, a 10,000-digit score causes a startup error. Ordinary values are not affected. |
| Storage failure | A write error after opening the score file can erase the previous leaderboard. The test injects disk-full behavior; use atomic replacement and visible failure feedback. |
| Gameplay timing | Current tests still reproduce a one-frame ghost-timer advance after player death and delayed edible-overlap resolution with invincibility. These are small timing issues; the former does not establish an extra death. |
| Optional API checks, outside defense scope | NaN passed directly to `dt_update()` and `Config(level_max_time=123)` constructed directly are not reachable through the normal clock/config-file path. They are not defense blockers. Embedded-NUL filenames are also an API-only case. |
| Synthetic runtime-error test | Exceptions injected into `Renderer.run()` demonstrate handler coverage only; no normal gameplay/config-file trigger was established. Do not label this a confirmed defense failure. |
| UI | Earlier screenshots show instructions/leaderboard clipping at 720p and panel overlap at 800×600. Layout fixes and a physical-display review remain open. |
| Packaging | `package.sh` still references absent `pac-man.spec` and `.itch.toml`; restore matching inputs, rebuild, extract and retest. |

Earlier passing clean-install, asset, maze and UI checks remain recorded below,
with normal timing-dependent regressions rerun under the restored constants.
The current test run is not a fresh coverage measurement. No claim of exhaustive behavior or platform
coverage is made.

### Release work remaining

1. Align numeric-boundary regression expectations with current limits and rerun.
2. Fix reproducible file-parsing and failed-save handling, then retest those cases.
3. Correct smaller-display layout and perform a human keyboard/mouse playthrough.
4. Restore packaging inputs, verify an extracted build and the hosted download.
5. Keep tests and docstrings in the final submission and complete human review.

Run `make test` and `make lint` with the environment activated. API-only and
fault-injection tests remain visible in the suite; a failure is not automatically
a defense-reachable bug.

---


## Earlier audit snapshot — 2026-12-06

This snapshot records the earlier audit before the movement timings and numeric
limits changed. The latest status above supersedes its current-status claims.
It is an audit, not a release approval. Production behavior was not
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

### Findings recorded in the earlier audit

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

- Documentation refresh: completed in the later update above; retain this list
  as a record of the earlier audit.
- Production docstrings: the earlier scan found 160 missing; all 160 are now
  documented and the latest AST scan finds none missing.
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
