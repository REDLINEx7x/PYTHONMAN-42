
import math
import pygame

from engine.grid import Grid
from engine.models import Cell, Direction
from engine.snapshot import GameSnapshot
from engine.creatures import GhostState
from .layout import GameLayout
from .assets import Assets
from .animation import MovementAnimation
from .maze_renderer import MazeRenderer
from .creature_renderer import CreatureRenderer
from .hud_renderer import HUDRenderer
from .ghost_panel import GhostPanel
from .cheat_panel import CheatPanel


class GameRenderer:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.font = pygame.font.Font(None, 36)
        self.layout = GameLayout(screen)
        self.assets = Assets()
        self.animation = MovementAnimation()
        self.maze_renderer = MazeRenderer(screen, self.layout)
        self.creature_renderer = CreatureRenderer(
            screen, self.layout, self.assets, self.animation,
        )

        self.death_animation = self.creature_renderer.death_animation
        self.death_position: tuple[float, float] = (0.0, 0.0)
        self.death_direction = Direction.EAST

        self.death_snapshot: GameSnapshot | None = None

        self.player_start: tuple[float, float] = (0.0, 0.0)
        self.player_target: tuple[float, float] = (0.0, 0.0)

        self.ghost_starts: list[tuple[float, float]] = []
        self.ghost_targets: list[tuple[float, float]] = []
        self.death_ghost_positions: list[tuple[float, float]] = []

        self.collision_indices: list[int] = []
        self.contact_duration = 0.2
        self.contact_progress = 0.0
        self.contact_steps = 1
        self.frozen_time: int | None = None

        self.hud_renderer = HUDRenderer(screen, self.layout)
        self.ghost_panel = GhostPanel(screen, self.layout, self.assets)
        self.cheat_panel = CheatPanel(screen, self.layout)

    def draw_maze(self, grid: Grid) -> None:
        self.maze_renderer.draw_maze(grid)

    def draw_supergums(
        self,
        supergums: frozenset[tuple[int, int]],
    ) -> None:
        self.maze_renderer.draw_supergums(supergums)

    def draw_pacgums(
        self,
        pacgums: frozenset[tuple[int, int]],
    ) -> None:
        self.maze_renderer.draw_pacgums(pacgums)

    def draw_pacman(
        self,
        row: float,
        col: float,
        direction: Direction,
    ) -> None:
        if self.death_animation.active:
            row, col = self.death_position
            direction = self.death_direction

        self.creature_renderer.draw_pacman(row, col, direction)

    def draw_ghosts(self, snapshot: GameSnapshot) -> None:
        if (
            self.death_animation.active
            and self.death_snapshot is not None
        ):
            self.creature_renderer.draw_ghosts(
                self.death_snapshot,
                self.death_ghost_positions,
                self.frozen_time,
            )
        else:
            self.creature_renderer.draw_ghosts(snapshot)

    def draw_hud(
        self,
        score: int,
        lives: int,
        level: int,
        time_left: int,
        status: str = "PLAYING",
    ) -> None:
        self.hud_renderer.draw_hud(
            score, lives, level, time_left, status
        )

    def draw_controls_bar(self) -> None:
        self.hud_renderer.draw_controls_bar()

    def draw_ghost_panel(
        self, ghosts: list[tuple[Cell, Cell, GhostState]],
    ) -> None:
        if (
            self.death_animation.active
            and self.death_snapshot is not None
        ):
            ghosts = self.death_snapshot.ghosts

        self.ghost_panel.draw_ghost_panel(ghosts)

    def get_clicked_cheat(
        self,
        position: tuple[int, int],
    ) -> int | None:
        return self.cheat_panel.get_clicked_cheat(position)

    def draw_cheat_panel(
        self,
        invincible: bool,
        freeze: bool,
        speed: bool,
        lives: int,
    ) -> None:
        self.cheat_panel.draw_cheat_panel(
            invincible, freeze, speed, lives
        )

    def reset_movement_animation(self) -> None:
        self.animation.reset_movement_animation()

    def start_death_animation(
        self,
        previous_snapshot: GameSnapshot,
        death_snapshot: GameSnapshot,
        direction: Direction,
    ) -> None:
        self.reset_death_animation()

        self.death_snapshot = death_snapshot
        self.death_direction = direction

        self.player_start = (
            self.animation.get_player_visual_position(
                previous_snapshot
            )
        )

        self.player_target = (
            float(death_snapshot.pacu_position.row),
            float(death_snapshot.pacu_position.col),
        )

        self.ghost_starts = [
            self.animation.get_ghost_visual_position(
                index, previous_snapshot
            )
            for index in range(len(previous_snapshot.ghosts))
        ]

        # Frozen ghosts must stay at their interpolated positions, even
        # while the player finishes moving into visual contact.
        self.ghost_targets = (
            self.ghost_starts.copy()
            if death_snapshot.freeze
            else [
                (float(position.row), float(position.col))
                for position, _, _ in death_snapshot.ghosts
            ]
        )

        self.death_position = self.player_start
        self.death_ghost_positions = self.ghost_starts.copy()

        self.collision_indices = [
            index
            for index, (position, _, state)
            in enumerate(death_snapshot.ghosts)
            if (
                position == death_snapshot.pacu_position
                and state == GhostState.CHASE
                and not death_snapshot.invincible
            )
        ]

        self.contact_duration = max(
            0.001,
            death_snapshot.ghost_interval,
            0.1 if death_snapshot.speed else 0.2,
        )

        self.contact_steps = self.calculate_contact_steps()

        if not self.collision_indices:
            self.start_dissolving()
            return

        self.death_animation.start_contact()
        self.update_death_animation()

    def calculate_contact_steps(self) -> int:
        positions = [
            (self.player_start, self.player_target),
            *zip(self.ghost_starts, self.ghost_targets),
        ]

        max_distance = 0.0

        for start, target in positions:
            row_distance = (
                abs(target[0] - start[0])
                * self.layout.cell_height
            )

            col_distance = (
                abs(target[1] - start[1])
                * self.layout.cell_width
            )

            distance = math.hypot(
                row_distance,
                col_distance,
            )

            max_distance = max(max_distance, distance)

        return max(1, math.ceil(max_distance * 4))

    def set_contact_positions(self, progress: float) -> None:
        self.death_position = self.death_animation.interpolate(
            self.player_start,
            self.player_target,
            progress,
        )

        self.death_ghost_positions = [
            self.death_animation.interpolate(
                start, target, progress
            )
            for start, target in zip(
                self.ghost_starts,
                self.ghost_targets,
            )
        ]

    def has_visual_contact(self, now: int) -> bool:
        snapshot = self.death_snapshot

        if snapshot is None:
            return False

        return any(
            self.creature_renderer.has_pixel_contact(
                self.death_position,
                self.death_direction,
                self.death_ghost_positions[index],
                index,
                snapshot,
                now,
            )
            for index in self.collision_indices
        )

    def update_death_animation(self) -> None:
        if not self.death_animation.is_contact_phase():
            return

        now = pygame.time.get_ticks()

        self.creature_renderer.freeze_pacman_frame(now)
        self.frozen_time = now

        elapsed = self.death_animation.get_contact_elapsed()

        progress = min(
            elapsed / self.contact_duration,
            1.0,
        )

        start_progress = self.contact_progress

        steps = max(
            1,
            math.ceil(
                (progress - start_progress)
                * self.contact_steps
            ),
        )

        for step in range(steps + 1):
            current_progress = (
                start_progress
                + (progress - start_progress) * step / steps
            )

            self.set_contact_positions(current_progress)

            if self.has_visual_contact(now):
                self.contact_progress = current_progress
                self.start_dissolving(now)
                return

        self.contact_progress = progress

        if progress >= 1.0:
            if self.continue_frozen_contact():
                return
            # Logical collision exists, but sprite masks
            # did not overlap. Report the inconsistency
            # and finish the death instead of freezing forever.
            print(
                "Warning: logical collision without "
                "visual pixel contact."
            )
            self.start_dissolving(now)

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

    def start_dissolving(
        self,
        now: int | None = None,
    ) -> None:
        if now is None:
            now = pygame.time.get_ticks()

        self.frozen_time = now
        self.creature_renderer.freeze_pacman_frame(now)
        self.death_animation.start()

    def is_death_animation_active(self) -> bool:
        return self.death_animation.active

    def is_death_animation_finished(self) -> bool:
        return self.death_animation.is_finished()

    def reset_death_animation(self) -> None:
        self.death_animation.reset()
        self.creature_renderer.reset_pacman_frame()

        self.death_snapshot = None
        self.ghost_starts.clear()
        self.ghost_targets.clear()
        self.death_ghost_positions.clear()
        self.collision_indices.clear()

        self.contact_progress = 0.0
        self.contact_steps = 1
        self.frozen_time = None

    def get_player_visual_position(
        self, snapshot: GameSnapshot
    ) -> tuple[float, float]:
        return self.animation.get_player_visual_position(snapshot)

    @property
    def pacman_sprite(self) -> pygame.Surface:
        return self.assets.pacman_sprites["right"][0]

    @property
    def ghost_sprites(self) -> list[pygame.Surface]:
        return self.assets.ghost_sprites
