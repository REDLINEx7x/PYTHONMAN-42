There were **two related problems**. Both came from the difference between a ghost’s **grid position** and its **visible position**.

The engine tracks a ghost in whole cells, such as `(1, 2)`. The renderer makes movement smooth by drawing it between its previous and current cells:

```python
visible_position = previous_position + (
    current_position - previous_position
) * progress
```

For example, a ghost moving from column `3` to column `2` at 40% progress appears at:

```python
visible_column = 3 + (2 - 3) * 0.4
# 2.6
```

So the engine considers the ghost in column `2`, while you see it at column `2.6`. Freezing keeps it at that visible position.

**1. Why the frozen ghost moved toward you**

The collision animation originally gave every ghost its grid cell center as its target:

```python
self.ghost_targets = [
    (float(position.row), float(position.col))
    for position, _, _ in death_snapshot.ghosts
]
```

That meant the frozen ghost still moved from `2.6` toward `2` during the animation.

I changed this in `shell/rendering/game_renderer.py`:

```python
self.ghost_targets = (
    self.ghost_starts.copy()
    if death_snapshot.freeze
    else [
        (float(position.row), float(position.col))
        for position, _, _ in death_snapshot.ghosts
    ]
)
```

When freeze is active, the ghost’s target equals its starting visible position. Interpolating between identical positions produces **no movement**.

**2. Why Pac-Man could die without touching the ghost**

After that fix, the ghost stayed still—but Pac-Man’s animation still ended at the shared cell center.

For example:

```text
Pac-Man's target:       column 2
Frozen ghost visible:  column 2.95
```

Pac-Man could reach column `2` while a visible gap remained. The animation had a fallback that started dissolving him when its movement finished, even if the sprite masks had not touched.

I added this check before that fallback:

```python
if progress >= 1.0:
    if self.continue_frozen_contact():
        return

    # Existing fallback for an unexpected lack of pixel contact.
    print("Warning: logical collision without visual pixel contact.")
    self.start_dissolving(now)
```

The new method gives Pac-Man an extra movement segment toward the frozen ghost:

```python
def continue_frozen_contact(self) -> bool:
    snapshot = self.death_snapshot
    if (snapshot is None or not snapshot.freeze
            or not self.collision_indices):
        return False

    target = min(
        (self.ghost_starts[index] for index in self.collision_indices),
        key=lambda position: math.dist(self.death_position, position),
    )
    if self.player_target == target:
        return False

    # Reach the shared cell first, then follow its corridor toward the
    # frozen sprite. This avoids cutting diagonally across a corner.
    self.player_start = self.death_position
    self.player_target = target

    row_delta = target[0] - self.player_start[0]
    col_delta = target[1] - self.player_start[1]

    if abs(row_delta) > abs(col_delta):
        self.death_direction = (
            Direction.SOUTH if row_delta > 0 else Direction.NORTH
        )
    elif col_delta:
        self.death_direction = (
            Direction.EAST if col_delta > 0 else Direction.WEST
        )

    self.contact_duration = max(
        0.001,
        math.dist(self.player_start, target)
        * (0.1 if snapshot.speed else 0.2),
    )
    self.contact_progress = 0.0
    self.contact_steps = self.calculate_contact_steps()
    self.death_animation.start_contact()
    return True
```

Pac-Man first reaches the shared cell, then moves toward the ghost’s visible position. This also handles corners without moving diagonally through a wall.

During that movement, the existing pixel-contact check stops him as soon as the sprites touch:

```python
self.set_contact_positions(current_progress)

if self.has_visual_contact(now):
    self.contact_progress = current_progress
    self.start_dissolving(now)
    return
```

The engine still detects collisions using grid cells. These changes make the **visual animation** show contact correctly before the dissolve. I verified this with actual sprite-mask tests for straight corridors and corners; all 46 tests passed.
