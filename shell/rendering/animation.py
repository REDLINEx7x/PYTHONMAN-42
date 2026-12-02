
import math
import random

import pygame

from engine.snapshot import GameSnapshot


class MovementAnimation:
    def __init__(self) -> None:
        pass

    def reset_movement_animation(self) -> None:
        pass

    def get_ghost_visual_position(
        self, index: int, snapshot: GameSnapshot
    ) -> tuple[float, float]:
        position, previous_position, _ = snapshot.ghosts[index]
        progress = snapshot.ghost_step_progress

        row_diff = position.row - previous_position.row
        col_diff = position.col - previous_position.col

        distance = abs(row_diff) + abs(col_diff)

        if distance != 1:
            return float(position.row), float(position.col)

        return (
            previous_position.row + row_diff * progress,
            previous_position.col + col_diff * progress,
        )

    def get_player_visual_position(
        self, snapshot: GameSnapshot
    ) -> tuple[float, float]:
        previous_row, previous_col = snapshot.pacu_previous_position
        current_row, current_col = snapshot.pacu_position
        progress = snapshot.player_step_progress

        row_diff = current_row - previous_row
        col_diff = current_col - previous_col

        distance = abs(row_diff) + abs(col_diff)

        if distance != 1:
            return float(current_row), float(current_col)

        row = previous_row + row_diff * progress
        col = previous_col + col_diff * progress

        return row, col


class DeathAnimation:
    def __init__(self) -> None:
        self.active = False
        self.phase = "IDLE"
        self.start_time = 0
        self.duration = 800
        self.grid_size = 16
        self.blocks: list[tuple[int, int]] = []

    @staticmethod
    def interpolate(
        start: tuple[float, float],
        target: tuple[float, float],
        progress: float,
    ) -> tuple[float, float]:
        progress = max(0.0, min(progress, 1.0))

        return (
            start[0] + (target[0] - start[0]) * progress,
            start[1] + (target[1] - start[1]) * progress,
        )

    @staticmethod
    def has_contact(
        player: tuple[float, float],
        ghost: tuple[float, float],
        cell_width: float,
        cell_height: float,
        contact_distance: float,
    ) -> bool:
        row_distance = (player[0] - ghost[0]) * cell_height
        col_distance = (player[1] - ghost[1]) * cell_width

        distance = math.hypot(row_distance, col_distance)

        return distance <= contact_distance

    def start_contact(self) -> None:
        self.reset()
        self.active = True
        self.phase = "CONTACT"
        self.start_time = pygame.time.get_ticks()

    def is_contact_phase(self) -> bool:
        return self.active and self.phase == "CONTACT"

    def get_contact_elapsed(self) -> float:
        if not self.is_contact_phase():
            return 0.0

        return (pygame.time.get_ticks() - self.start_time) / 1000.0

    def start(self) -> None:
        self.active = True
        self.phase = "DISSOLVING"
        self.start_time = pygame.time.get_ticks()

        self.blocks = [
            (row, col)
            for row in range(self.grid_size)
            for col in range(self.grid_size)
        ]

        random.shuffle(self.blocks)

    def is_dissolving(self) -> bool:
        return self.active and self.phase == "DISSOLVING"

    def get_progress(self) -> float:
        if not self.is_dissolving():
            return 0.0

        elapsed = pygame.time.get_ticks() - self.start_time

        return min(elapsed / self.duration, 1.0)

    def get_removed_blocks(self) -> list[tuple[int, int]]:
        progress = self.get_progress()
        count = int(len(self.blocks) * progress)

        return self.blocks[:count]

    def is_finished(self) -> bool:
        return self.is_dissolving() and self.get_progress() >= 1.0

    def reset(self) -> None:
        self.active = False
        self.phase = "IDLE"
        self.start_time = 0
        self.blocks.clear()
