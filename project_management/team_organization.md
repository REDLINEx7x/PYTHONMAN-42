# Team Organization

Team: **moamhouc and hiouzddou**. Updated **2026-12-07**.
Git identities: `REDLINEx7x` is **moamhouc**; `OUTAJJAJT`
is **hiouzddou**.

## Original responsibilities

The [October 27 work split](work_split.md) assigns A/moamhouc the engine and
B/hiouzddou the application shell, including packaging/tooling. It shares
README and management work, with section responsibilities listed in the note.
These are planned responsibilities. The table below records actual commit
contributions; for example, initial packaging was implemented by moamhouc.

## Who built each part

The division below follows commit contributions. Responsibilities overlap at the
engine/rendering boundary; neither layer is an exclusive editing restriction.

| Area | Main recorded contributor | Evidence |
| --- | --- | --- |
| Grid, creatures and engine foundations | moamhouc | `b211452`, `24eaca0`, `5c66fd1`, `62c9b73` |
| Reachability, fleeing behavior and difficulty | moamhouc | `ca58b81`, `4688190`, `7799f83`, `5358da5` |
| Configuration, menus and persistent scores | hiouzddou | `8a3deaf`, `371311f`, `89e5975`, `c470994` |
| Modular rendering and screens | hiouzddou | `f71a945`, `08062a2` |
| Movement snapshots and death animation | Both | moamhouc: `ecf90b3`, `f148ffe`; hiouzddou: `84e0d1b`, `b50d185`, `639e8dc` |
| Initial executable packaging | moamhouc | `227e821` adds spec, script, launch manifest, instructions and resource lookup |
| Final interface and type/style fixes | hiouzddou | `3d971da`, `2df6bba`, `554c185` |
| Final README, management documents and release acceptance | Both | Release responsibility: review this folder, README and final build |

## Commit contribution evidence

Three Git author names map to two people. Across `origin/main`, `origin/mohamed`
and `origin/hicham_branch`, there are **148 unique commits** as of 2026-12-05.
Shared commits are counted once; stash-only commits are excluded. Historical
author aliases are aggregated under the canonical identities above (OUTAJJAJT
includes 72 commits under a previous author name and 41 under this identity).
These are dated December 5 counts, not a recount of the current HEAD.

| Teammate | Canonical Git identity | All commits | Non-merge commits |
| --- | --- | --- | --- |
| moamhouc | REDLINEx7x | 35 | 30 |
| hiouzddou | OUTAJJAJT | 113 | 112 |
| Total | Two contributors | 148 | 142 |

Commit counts show recorded authorship, not hours, line-by-line personal writing
or relative effort. hiouzddou recorded many separate configuration, screen and
animation updates, while moamhouc recorded engine/behavior work and integration.
The module table links each contributor to specific changes; the count does not
measure the size or difficulty of those changes.

```bash
git log origin/main origin/mohamed origin/hicham_branch --format="%H | %an"
```

## Branch workflow

Development is recorded on `mohamed` and `hicham_branch`, with integration on
`main`. Both layers are represented in the history; merge commits show when
changes from main were incorporated into ongoing work.

- [6a8a9d0](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/6a8a9d0),
  November 30, attributed to OUTAJJAJT (hiouzddou), records a merge of main.
- [d8b9c04](https://github.com/REDLINEx7x/PYTHONMAN-42/commit/d8b9c04),
  December 1, authored by REDLINEx7x (moamhouc), merges main and resolves a
  configuration conflict. The diff includes configuration and rendering files.

These commits are evidence of integration and issue resolution. A merge author
is not proof that both teammates attended a review or jointly selected every
implementation choice. Actual joint agreements require the team's account.

## Decision and issue handling

The [decision log](decisions_and_risks.md) explains the implementation choices
against the subject and code. The engine/shell interface is the shared snapshot,
but Renderer also calls engine methods for input, cheats and progression. Changes
at this boundary need both sides checked together.
