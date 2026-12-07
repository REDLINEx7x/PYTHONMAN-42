# Project Timeline and Kanban

Team: **moamhouc and hiouzddou**. Updated **2026-12-07**.

Repository: [Pac-Man](https://github.com/REDLINEx7x/PYTHONMAN-42).



Git authors: **REDLINEx7x = moamhouc**; **OUTAJJAJT = hiouzddou**.

## Development timeline

The [original work split](work_split.md), dated **2026-10-27**, planned engine
ownership for moamhouc (A), application-shell ownership for hiouzddou (B), and
shared documents. The plan proposed 18 days, with days 3 to 12 in parallel; no calendar dates were set.
The Gantt shows actual commit windows from the first commit.


| Phase | Planned release scope | Actual commit window | Plan versus actual | Key commits |
| --- | --- | --- | --- | --- |
| Engine foundations | Playable engine with shared wall rules, player input and state transitions | Oct 27–Nov 17 | Engine implemented; regression coverage restored Dec 6, with numeric-boundary assumptions to align. | [9d76fb0](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/9d76fb0), [b211452](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/b211452), [24eaca0](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/24eaca0), [5c66fd1](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/5c66fd1), [62c9b73](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/62c9b73) |
| Configuration, interface and scores | Configurable ten-level game, menus, HUD and persistent top-ten scores | Nov 15–Dec 5 | Implemented; scripted menus, ten levels and score persistence passed. Visible interface review remains. | [8a3deaf](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/8a3deaf), [371311f](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/371311f), [89e5975](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/89e5975), [08062a2](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/08062a2), [8b75ca1](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/8b75ca1), [554c185](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/554c185) |
| Reachability, ghosts and difficulty | Chase/flee/respawn behavior and increasing difficulty | Nov 18–Dec 2 | Implemented; fleeing corrections Nov 26–28 and later difficulty refinements through Dec 2. | [ca58b81](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/ca58b81), [3c7c38d](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/3c7c38d), [4688190](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/4688190), [7799f83](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/7799f83), [5358da5](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/5358da5), [cd84884](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/cd84884) |
| QA and animation integration | Clean errors, passing lint, documented code and repeatable tests | Nov 19–Dec 5 | Dec 6 follow-up: regression coverage restored and 160 docstrings added; lint passes. | [7dd32f0](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/7dd32f0), [ce7e18b](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/ce7e18b), [034113f](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/034113f), [b50d185](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/b50d185), [f148ffe](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/f148ffe), [2df6bba](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/2df6bba) |
| Packaging and repository integration | Regeneratable executable ZIP and verified gaming-platform download | Dec 1–5 | Current script generates its spec; fresh build/extracted startup passed. Packaged play and publication remain open (A16/A19). | [227e821](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/227e821), [d8b9c04](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/d8b9c04), [7a7c5e1](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/7a7c5e1) |

Ghost fleeing and bouncing required extra iteration on November 26–28; difficulty
and movement fixes continued through December 2. Interface and QA work overlapped
through December 5.

## Original plan versus implementation

| Original plan | Actual implementation / progress | Evidence |
| --- | --- | --- |
| Separate engine (A) and shell (B), with shared documentation | Engine and rendering modules developed in parallel; snapshot/input boundary integrated across both contributors | Original work split; contribution and phase tables |
| B owns packaging | Initial root packaging implementation was committed by moamhouc (A); packaging ownership crossed the planned layer split | `227e821` |
| Engine unit tests planned with pytest; shell tests for config/highscores | Unittest regression suite added for engine, configuration and UI behavior | Acceptance test plan and A06/A07 |
| MLX rendering proposed | Current shell uses pygame-ce | shell/renderer.py; technical decision log |
| Define typed Config, GameEngine, GameState and HighscoreManager interfaces before parallel development | Current API uses Engine(config), dt_update, separate pause/cheat methods and GameSnapshot for rendering; GameState is the status enum | engine/gameengine.py, engine/snapshot.py, shell/highscores.py |
| Suggested 18-day plan with parallel work and shared integration | Recorded development spans October 27–December 5; engine/UI phases overlap, fleeing was revised November 26–28, integration continued into December | Commit milestones and Gantt below |

## Gantt chart

Bars show actual commit windows. Their end dates are exclusive, including the
last milestone day. `done` marks the recorded implementation window; final release
acceptance is tracked on the board below.

```mermaid
gantt
    title Pac-Man Development Timeline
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
| Grid/player/engine — moamhouc | Regression suite review — moamhouc | Review regression cases — moamhouc, shell cases hiouzddou |
| Config/menus/normal score flow — hiouzddou | Ghost/collision coverage — moamhouc | Atomic leaderboard save and failure feedback — hiouzddou |
| Production docstrings added (`e149f94`) — moamhouc | Docstring clarity — Both | Small-screen layout fixes — hiouzddou |
| Fresh locked install — moamhouc | Evaluator's supplied wheel — moamhouc | Oversized JSON integer handling — hiouzddou |
| Local package build/startup (`66d795d`) — moamhouc | Packaged keyboard/mouse playthrough — hiouzddou | Rebuild ZIP with corrected README — moamhouc |
| Later-level RNG corrected (`e149f94`) — moamhouc | Cross-review of engine — hiouzddou | Publish and download-test build — moamhouc |
| Score reload/bad-record checks — hiouzddou | Cross-review of shell — moamhouc | Profile 35×35 frightened updates — moamhouc |

