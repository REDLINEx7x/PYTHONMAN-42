# Pac-Man Work Split

Plan date: **October 27, 2026**
Team: **moamhouc and hiouzddou**

We split the work into two layers so we could develop the game in parallel.
moamhouc would handle the game rules and engine. hiouzddou would handle the
application around it: configuration, graphics, input, scores and packaging.
The README and project management documents were shared work.

This was our starting plan. The [timeline](timeline.md) shows how the work
actually progressed and where responsibilities changed.

## moamhouc — game engine

The engine would run without opening a graphical window. Its responsibilities
were:

- Adapt the assigned A-Maze-ing package without changing it, request
  `perfect=False`, and convert its output into our grid.
- Define the grid, cells, player, ghosts, pellets and game states.
- Implement movement, wall checks, collisions, lives, respawning and scoring.
- Make ghosts chase the player, flee while edible and return after being eaten.
- Handle the power-pellet timer, level timer, level changes and win/lose states.
- Support at least ten levels and carry score and remaining lives between them.
- Implement cheat effects: invincibility, frozen ghosts, extra lives, speed and
  level skip.
- Test the engine rules. The initial note proposed pytest for this work.

## hiouzddou — application shell

The shell would connect the engine to the player and handle files and startup.
Its responsibilities were:

- Launch through `python3 pac-man.py config.json`, accepting one argument.
- Read configuration with comments, validate values, apply safe defaults and
  report errors clearly.
- Load and save the top ten scores, validate player names and handle bad files.
- Open the game window and draw the maze, actors and HUD.
- Handle movement keys, pause/resume, cheat keys and menu input.
- Build the main menu, instructions, highscores, pause, result and name-entry
  screens.
- Prepare the executable package, root build script/spec and private itch.io
  build.
- Set up the Makefile, .gitignore, flake8 and mypy, and test configuration and
  score handling.

The initial graphics choice in the note was MLX. The implementation later used
pygame-ce. Packaging was assigned to hiouzddou in this plan; the first packaging
commit was made by moamhouc.

## Shared documentation

Each person would explain the part they worked on, with both reviewing the
shared sections.

| Document or section | Planned responsibility |
| --- | --- |
| README: configuration, highscores and instructions | hiouzddou |
| README: maze generation, implementation and architecture | moamhouc |
| README: description, resources, AI use and project management | Both |
| Timeline and Kanban | Both, with one person maintaining updates |
| Risks and acceptance tests | Both, with the other person maintaining updates |
| Contributions and blockers | Both |

## Interface between the layers

We planned to define typed interfaces early so neither side had to wait for the
other to be finished.

| Interface | What it needed to provide |
| --- | --- |
| Config | Lives, scoring values, seed, level sizes, time limit and score-file path |
| Engine API | Start a game, set a direction, advance time, pause and apply cheats |
| State passed to rendering | Grid, actor positions and ghost states, pellets, score, lives, level, time and game status |
| Highscore manager | Load scores, add a valid result and return the top ten |

The note proposed names such as `GameEngine`, `update(dt)`, `toggle_pause()` and
`top10()`. These were starting API ideas, not the final method names. The current
code uses `Engine`, `dt_update`, separate pause/cheat methods and `GameSnapshot`
for rendering.

A temporary state object would let the shell be developed before the engine was
complete. The engine could be checked independently of the window.

## Work sequence and review

The note suggested an 18-day sequence, with days 3–12 spent working in parallel
and shared stages for integration and review. We did not set fixed calendar
phase deadlines. Actual dates are recorded in the timeline.

The plan also included regular walkthroughs of each other's code so both of us
could explain the whole program and handle a small change during the defense.
