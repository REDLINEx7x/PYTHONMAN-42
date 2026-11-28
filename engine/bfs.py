from collections import deque

from engine.models import Cell, Direction
from engine.grid import Grid


def path_finding(
    grid: Grid, start: Cell, target: Cell
) -> list[Direction]:
    """Return a shortest path from start to target as directions."""
    if start == target:
        return []

    queue: deque[tuple[Cell, list[Direction]]] = deque()
    queue.append((start, []))
    visited: set[Cell] = {start}

    while queue:
        current_cell, path = queue.popleft()
        if current_cell == target:
            return path

        for direction, neighbor in grid.open_neighbors(current_cell):
            if neighbor in visited:
                continue
            visited.add(neighbor)
            new_path = path + [direction]
            queue.append((neighbor, new_path))
    return []
