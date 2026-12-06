# Blockers and Integration Issues

Team: **moamhouc and hiouzddou**. Updated **2026-12-06**.

We tracked technical integration problems through fixes and merge commits.
The windows below describe dated work; only measured blocking time would be
reported as a blocking duration.

| Period / evidence | Problem or integration point | Response and current status | Observed work window / measured block duration |
| --- | --- | --- | --- |
| Nov 18, `ca58b81`; current Engine._find_open_centre | Sealed maze cells can make spawn/pellet placement unusable | Find an open center and place pellets only on reachable cells; implemented | One dated milestone; blocking duration not measured |
| Nov 26–28, `4688190`, `7799f83`, `b71879f` | Frightened ghosts needed fleeing and bouncing corrections | Choose safe moves by path distance and reverse when safer; implemented | Nov 26–28: two elapsed calendar days between first/last dated fixes; uninterrupted blocking time not measured |
| Nov 28, `c49aa44` | Commit records a merge correction | Engine adjustment committed; cause and time lost are not recorded | Single dated correction; duration not measured |
| Dec 1, `d8b9c04` | Configuration conflict while merging main | Config and rendering changes reconciled in the merge commit | Merge completed Dec 1; duration not measured |
| Dec 2–3, `84e0d1b`, `b50d185`, `639e8dc`, `f148ffe` | Logical movement and visible death needed synchronization | Snapshot previous positions/progress and death capture feed renderer interpolation and contact/dissolve phases | Dec 2–3: one elapsed calendar day across recorded changes; duration not measured |
| Dec 5, `7a7c5e1`; current working files | Cleanup removed packaging inputs and test files | Spec and manifest remain absent; package regeneration is blocked. Test discovery is restored with 109 methods | Identified Dec 5; suite assumptions/failures remain Dec 6 |

## Current follow-up — December 6

- Completed: restore test discovery, update documentation and add all 160 missing
  production docstrings. The AST scan now finds zero missing docstrings.
- Open: align tests with current numeric limits, handle
  oversized JSON integers, preserve scores on failed saves, correct smaller-screen
  layout, and restore packaging inputs before a fresh release check.
- Not defense blockers: directly injected NaN, direct Config construction, and
  synthetic exceptions without a demonstrated normal-input reproduction.

See the [latest validation status](acceptance_tests.md#latest-documentation-and-validation-status--2026-12-06)
for current results; earlier passing smoke checks are historical.
