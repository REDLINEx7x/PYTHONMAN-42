# Blockers and Integration Issues

Team: **moamhouc and hiouzddou**. Updated **2026-12-07**.

We tracked blocking points through fixes, merge commits and design discussions.
Where a commit exists it is listed as evidence. Only measured blocking time is
reported as a duration; otherwise the table says it was not measured.

## Engine and integration blockers

| Period / evidence | Blocking point | Response and current status | Observed work window / measured block duration |
| --- | --- | --- | --- |
| Early engine work | The maze generator is an external wheel with an unfamiliar interface, and the engine needed real mazes to be tested | Built and tested the engine against a stand-in maze first; wrote the adapter once its interface was read from the package documentation; implemented | Duration not measured |
| Start of parallel work | Engine and shell were developed in parallel and needed an agreed way to talk to each other | One read-only `GameSnapshot` is the only data the screen reads; new fields are added, existing ones are not renamed; implemented | Duration not measured |
| Start of parallel work | Unclear owner for configuration parsing | Settled by layer: the shell loads and validates the configuration, the engine receives only the values it needs; implemented | Duration not measured |
| Design stage | The subject gives only indicative key names and does not list ghost or player step times | Kept the subject's key names with defaults and ranges; step times and durations are engine constants; documented in the README | Duration not measured |
| Design stage | The first plan assumed one or three levels, but the subject requires at least ten | Plan corrected; the loader fills short level lists up to ten with built-in defaults; implemented | Duration not measured |
| Design stage | Open rules had to be decided before the engine loop could be finished: ghost respawn during a power pellet, one routine for losing a life, order of collision and pickup | One respawn rule, one life-loss routine, collision resolved before the pickup; implemented. The rule for a win and a collision on the same step remains undecided | Duration not measured |
| Nov 18, `ca58b81`; current `Engine._find_open_centre` | Sealed maze cells (the generator's "42" pattern) can make the player start or pellets unreachable; seed 0 gives a different maze every run, so a bug could not be reproduced | Start at the nearest open cell to the centre; pellets only on reachable cells; default seed 42 for level 1; implemented | One dated milestone; blocking duration not measured |
| Nov 26–28, `4688190`, `7799f83`, `b71879f` | Frightened ghosts needed fleeing and bouncing corrections | Choose safe moves by path distance and reverse when safer; implemented | Nov 26–28: two elapsed calendar days between first and last dated fixes; uninterrupted blocking time not measured |
| Nov–Dec, difficulty work (`5358da5`) | Ghost tuning problems: ghosts turning 180° at random when their chase accuracy is low, ghost speed that could become too fast on later levels, and a leftover `hunters` field in the difficulty profile that nothing used | Wandering ghosts no longer reverse unless they are in a dead end; the ghost step time has a minimum (`GHOST_STEP_FLOOR`); the unused `hunters` field was removed so no dead code is left; implemented | Duration not measured |
| Engine updates, before the final tests | Timing and indexing errors in the engine loop: an off-by-one when building a level's data (level number versus list position), the ghost interval changing before the player's step ran, and ghosts stalling when the shortest-path search found no path | Level index corrected; the ghost timer is rescaled whenever its interval changes; a ghost with no path now wanders instead of stopping; resolved. Still open: the ghost timer keeps advancing in the frame of a fatal collision, and non-finite time values are accepted (F05, F07 in [acceptance_tests.md](acceptance_tests.md)) | Duration not measured |
| Nov 28, `c49aa44` | Commit records a merge correction | Engine adjustment committed; cause and time lost are not recorded | Single dated correction; duration not measured |
| Dec 1, `d8b9c04` | Configuration conflict while merging main | Config and rendering changes reconciled in the merge commit | Merge completed Dec 1; duration not measured |
| Dec 2–3, `84e0d1b`, `b50d185`, `639e8dc`, `f148ffe` | The player appeared to flip direction on screen, and the cause lay across both layers: the screen predicted the direction, while the engine did not expose the previous step. Neither owner could fix it alone | The engine publishes previous positions and step progress; the screen interpolates from them and no longer predicts; contact and dissolve phases added. Debugging used input logs and a reading of the renderer | Dec 2–3: one elapsed calendar day across recorded changes; duration not measured |
| Throughout | Each teammate had to be able to explain the whole program, including the engine's time system (`dt`, accumulators, step intervals) | Written walkthroughs with worked numbers; the `dt` cap and its reason are documented in the README | Ongoing; not measured |


## Shell blockers

| Blocking point | Response and current status |
| --- | --- |
| Pac-Man's movement was not smooth, especially when changing direction | Movement is drawn between the previous and the current cell using the progress value in the snapshot; implemented |
| Pac-Man did not face the correct direction when moving or stopping against a wall | The facing direction comes from the last step, and falls back to the last key pressed when there is no step; implemented |
| Collision detection triggered the death before Pac-Man visually touched a ghost | A contact phase moves the actors until their sprites overlap (pixel-mask test) before the dissolve starts; implemented |
| Ghosts kept moving during Pac-Man's death animation instead of freezing immediately | The animation draws the ghosts from a snapshot taken at the moment of death, so they stay frozen; implemented |
| Pac-Man and ghost respawn animations were not synchronized | Death, contact and dissolve phases are driven by one animation object, and gameplay resumes only when it finishes; implemented. A visual check on a physical display is still pending |
| Ghost animations had to follow each level's difficulty | The snapshot carries each level's ghost interval and step progress, so the drawing speed follows the ghosts' real speed; implemented |


No interpersonal conflict is recorded. The blockers above were technical or came
from the wording of the subject.
