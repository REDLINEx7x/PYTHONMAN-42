# Project Management

Team: **moamhouc and hiouzddou**. Updated **2026-12-06**.


| Document | Purpose |
| --- | --- |
| [Original work split](work_split.md) | October 27 plan, edited for readability; layer ownership, shared work and proposed interface |
| [Timeline, Gantt and Kanban](timeline.md) | Development milestones, actual progress and named release cards |
| [Project analysis, decisions and risks](decisions_and_risks.md) | Implementation choices, dated commit evidence, risk owners and status |
| [Team organization](team_organization.md) | Two-person author mapping, contributions and release review process |
| [Blockers](blockers.md) | Technical conflicts, resolutions, observed work windows and open follow-up |
| [Acceptance tests](acceptance_tests.md) | Acceptance cases, recorded results and tested artifact details |

The work split uses the teammate names from the original A/B assignments:
**A = moamhouc**, **B = hiouzddou**. It records planned responsibilities; the
contribution table and acceptance results record actual work. The timeline
contains the Gantt for the recorded development dates.

## Current status

The regression suite is present and discovers 109 test methods. The latest run
is not fully passing; it includes stale numeric-limit assumptions and optional
API checks outside the agreed defense scope. All 160 missing production
docstrings have been added, and the current AST scan finds zero missing.
README collision ordering and configuration limits now match the code.

The [latest acceptance status](acceptance_tests.md#latest-documentation-and-validation-status--2026-12-06)
is the source of truth for current validation. Packaging inputs, file robustness,
small-screen layout and final release review remain open. Earlier dated results
are retained as history rather than presented as current guarantees.

## One-minute tour

1. Show the five development phases and one commit milestone on the timeline.
2. Point to a completed card and the next release task with its owner.
3. Explain one technical choice and one risk mitigation.
4. Show the two-person contribution table and one resolved technical blocker.
5. Finish with a passing acceptance result, an open human check and the tested
   artifact record.

This folder records the work split, development history, technical choices,
integration issues and acceptance results.
