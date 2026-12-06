# Project Timeline and Kanban

Team: **moamhouc and hiouzddou**. Updated **2026-12-06**.
Kickoff: **2026-10-27**. Defense: **2026-12-05**.
Repository: [PYTHONMAN-42](https://github.com/REDLINEx7x/PYTHONMAN-42).

Git authors: **REDLINEx7x = moamhouc**; **Hicham Ouzddou / OUTAJJAJT = hiouzddou**.

## Development timeline

The [original work split](work_split.md), dated **2026-10-27**, planned engine
ownership for moamhouc (A), application-shell ownership for hiouzddou (B), and
shared documents. It proposed an 18-day sequence, but the exported chart is an
embedded-content placeholder and supplies no phase dates. No fixed calendar
deadlines were set; the Gantt shows actual commit windows from the first commit.
Defense date: **2026-12-05**.

The **release baseline — 2026-12-05** below compares final release scope with
actual progress; the original plan was the layer ownership split above.

| Phase | Planned release scope | Actual commit window | Plan versus actual | Key commits |
| --- | --- | --- | --- | --- |
| Engine foundations | Playable engine with shared wall rules, player input and state transitions | Oct 27–Nov 17 | Engine implemented; regression coverage restored Dec 6, with numeric-boundary assumptions to align. | [9d76fb0](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/9d76fb0), [b211452](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/b211452), [24eaca0](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/24eaca0), [5c66fd1](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/5c66fd1), [62c9b73](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/62c9b73) |
| Configuration, interface and scores | Configurable ten-level game, menus, HUD and persistent top-ten scores | Nov 15–Dec 5 | Implemented; scripted menus, ten levels and score persistence passed. Visible interface review remains. | [8a3deaf](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/8a3deaf), [371311f](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/371311f), [89e5975](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/89e5975), [08062a2](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/08062a2), [8b75ca1](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/8b75ca1), [554c185](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/554c185) |
| Reachability, ghosts and difficulty | Chase/flee/respawn behavior and increasing difficulty | Nov 18–Dec 2 | Implemented; fleeing corrections Nov 26–28 and later difficulty fixes. Respawn/expiry regressions are present; latest suite status is in acceptance tests. | [ca58b81](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/ca58b81), [3c7c38d](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/3c7c38d), [4688190](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/4688190), [7799f83](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/7799f83), [5358da5](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/5358da5), [cd84884](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/cd84884) |
| QA and animation integration | Clean errors, passing lint, documented code and repeatable tests | Nov 19–Dec 5 | Dec 6 follow-up: regressions restored and 160 docstrings added; lint passes. Suite alignment and remaining failures are open. | [7dd32f0](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/7dd32f0), [ce7e18b](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/ce7e18b), [034113f](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/034113f), [b50d185](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/b50d185), [f148ffe](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/f148ffe), [2df6bba](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/2df6bba) |
| Packaging and repository integration | Regeneratable executable ZIP and verified gaming-platform download | Dec 1–5 | Spec and manifest are absent; current package regeneration is blocked. Historical startup check retained in A16; visual play and publication remain open. | [227e821](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/227e821), [d8b9c04](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/d8b9c04), [7a7c5e1](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/7a7c5e1) |

Ghost fleeing and bouncing required extra iteration on November 26–28; difficulty
and movement fixes continued through December 2. Interface and QA work overlapped
through December 5.

## Original plan versus implementation

| Original plan | Actual implementation / progress | Evidence |
| --- | --- | --- |
| Separate engine (A) and shell (B), with shared documentation | Engine and rendering modules developed in parallel; snapshot/input boundary integrated across both contributors | Original work split; contribution and phase tables |
| B owns packaging | Initial root packaging implementation was committed by moamhouc (A); packaging ownership crossed the planned layer split | `227e821` |
| Engine unit tests planned with pytest; shell tests for config/highscores | Current unittest suite discovers 109 methods; latest numeric-limit assumptions need alignment | Acceptance test plan and A06/A07 |
| MLX rendering proposed | Current shell uses pygame-ce | shell/renderer.py; technical decision log |
| Define typed Config, GameEngine, GameState and HighscoreManager interfaces before parallel development | Current API uses Engine(config), dt_update, separate pause/cheat methods and GameSnapshot for rendering; GameState is the status enum | engine/gameengine.py, engine/snapshot.py, shell/highscores.py |
| Suggested 18-day plan with parallel work and shared integration | Recorded development spans October 27–December 5; engine/UI phases overlap, fleeing was revised November 26–28, integration continued into December | Commit milestones and Gantt below |

## Gantt chart

Bars show actual commit windows. Their end dates are exclusive, including the
last milestone day. `done` marks the recorded implementation window; final release
acceptance is tracked on the board below.

```mermaid
gantt
    title PYTHONMAN-42 Development Timeline
    dateFormat YYYY-MM-DD
    axisFormat %b %d
    todayMarker off

    section Foundations
    Engine foundations :done, p1, 2026-10-27, 2026-11-18

    section Interface
    Configuration interface and scores :done, p2, 2026-11-15, 2026-12-06

    section Game Behavior
    Reachability ghosts and difficulty :done, p3, 2026-11-18, 2026-12-03

    section Integration and Delivery
    QA and animation integration :done, p4, 2026-11-19, 2026-12-06
    Packaging and repository integration :done, p5, 2026-12-01, 2026-12-06

    section Defense
    Defense :milestone, defense, 2026-12-05, 0d
```

## Progress tracking

We used feature completion rather than fixed phase deadlines. The table above
records the implementation windows; the board below tracks what is implemented,
what has been checked, and what remains for release. Ghost fleeing and bouncing
needed further work on November 26–28, and animation/screen integration continued
through December 5. Packaging was first added on December 1.

## Release Kanban

Each card has a lead owner. Both teammates review the final release.

| Done | Review | To Do |
| --- | --- | --- |
| Grid/player/engine — moamhouc | HUD/layout/animation timing — hiouzddou | Packaged keyboard/mouse playthrough — hiouzddou |
| Config/menus/highscores — hiouzddou | Ghost/collision coverage — moamhouc | Publish/download-test Itch.io build — moamhouc |
| README/status/AI disclosure refreshed — hiouzddou | Human review of docstrings/tests — Both | — |
| Regression suite restored — moamhouc | Current numeric-limit test expectations — moamhouc | Resolve file-input/save failures — hiouzddou |
| 160 missing docstrings added — moamhouc | Evaluator's original wheel — moamhouc | — |
| Score reload/bad-record checks PASS — hiouzddou | Cross-review of engine — hiouzddou | — |
| Local wheel replay PASS — moamhouc | Cross-review of shell — moamhouc | Restore packaging spec/manifest — moamhouc |
| Historical ZIP startup check — moamhouc | — | Retest final package configuration — moamhouc |

The latest run has 109 methods, 99 passing and 10 with failures/errors; this
includes stale assumptions and out-of-scope API probes, not 10 confirmed defense
bugs. Results and scope are in [acceptance tests](acceptance_tests.md). Implementation
responsibilities are in [team organization](team_organization.md).

See [acceptance tests](acceptance_tests.md) for the final walkthrough and
[decisions and risks](decisions_and_risks.md) for implementation choices and
release mitigations. [Blockers](blockers.md) records integration issues.
