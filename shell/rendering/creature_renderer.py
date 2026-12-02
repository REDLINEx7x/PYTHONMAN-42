
import pygame

from .layout import GameLayout
from .assets import Assets
from .animation import MovementAnimation, DeathAnimation
from engine.models import Direction
from engine.creatures import GhostState
from engine.snapshot import GameSnapshot


class CreatureRenderer:
    def __init__(
        self,
        screen: pygame.Surface,
        layout: GameLayout,
        assets: Assets,
        animation: MovementAnimation,
    ) -> None:
        self.screen = screen
        self.layout = layout
        self.assets = assets
        self.animation = animation
        self.death_animation = DeathAnimation()
        self.mouth_animation_speed = 200
        self.death_frame_time: int | None = None

    def get_sprite_size(self) -> int:
        return max(
            1,
            int(min(self.layout.cell_width, self.layout.cell_height)) - 4,
        )

    def get_sprite_rect(
        self,
        sprite: pygame.Surface,
        row: float,
        col: float,
    ) -> pygame.Rect:
        center_x = self.layout.offset_x + round(
            (col + 0.5) * self.layout.cell_width
        )

        center_y = self.layout.offset_y + round(
            (row + 0.5) * self.layout.cell_height
        )

        return sprite.get_rect(
            center=(center_x, center_y)
        )

    def get_pacman_sprite(
        self,
        direction: Direction,
        now: int,
    ) -> pygame.Surface:
        animation_frame = (
            now // self.mouth_animation_speed
        ) % 2

        image = (
            self.assets.pacman_sprite
            if animation_frame == 0
            else self.assets.pacman_closed_sprite
        )

        angles = {
            Direction.EAST: 0,
            Direction.WEST: 180,
            Direction.NORTH: 90,
            Direction.SOUTH: 270,
        }

        sprite_size = self.get_sprite_size()

        sprite = pygame.transform.scale(
            image,
            (sprite_size, sprite_size),
        )

        return pygame.transform.rotate(
            sprite,
            angles.get(direction, 0),
        )

    def get_ghost_sprite(
        self,
        index: int,
        snapshot: GameSnapshot,
        now: int,
    ) -> pygame.Surface:
        _, _, state = snapshot.ghosts[index]

        normal_sprite = self.assets.ghost_sprites[
            index % len(self.assets.ghost_sprites)
        ]

        if state == GhostState.EATEN:
            image = self.assets.eaten_sprite

        elif state == GhostState.FRIGHTENED:
            if 0 < snapshot.edible_timer <= 2.0:
                flash_frame = (now // 200) % 2

                image = (
                    self.assets.frightened_sprite
                    if flash_frame == 0
                    else normal_sprite
                )
            else:
                image = self.assets.frightened_sprite

        else:
            image = normal_sprite

        sprite_size = self.get_sprite_size()

        return pygame.transform.scale(
            image,
            (sprite_size, sprite_size),
        )

    def has_pixel_contact(
        self,
        player_position: tuple[float, float],
        direction: Direction,
        ghost_position: tuple[float, float],
        ghost_index: int,
        snapshot: GameSnapshot,
        now: int,
    ) -> bool:
        player_sprite = self.get_pacman_sprite(
            direction,
            now,
        )

        ghost_sprite = self.get_ghost_sprite(
            ghost_index,
            snapshot,
            now,
        )

        player_rect = self.get_sprite_rect(
            player_sprite,
            *player_position,
        )

        ghost_rect = self.get_sprite_rect(
            ghost_sprite,
            *ghost_position,
        )

        if not player_rect.colliderect(ghost_rect):
            return False

        player_mask = pygame.mask.from_surface(player_sprite)
        ghost_mask = pygame.mask.from_surface(ghost_sprite)

        offset = (
            ghost_rect.x - player_rect.x,
            ghost_rect.y - player_rect.y,
        )

        return player_mask.overlap(
            ghost_mask,
            offset,
        ) is not None

    def draw_pacman(
        self,
        row: float,
        col: float,
        direction: Direction,
    ) -> None:
        now = (
            pygame.time.get_ticks()
            if self.death_frame_time is None
            else self.death_frame_time
        )

        sprite = self.get_pacman_sprite(
            direction,
            now,
        )

        if self.death_animation.is_dissolving():
            sprite = self.apply_death_effect(sprite)

        rect = self.get_sprite_rect(
            sprite,
            row,
            col,
        )

        self.screen.blit(sprite, rect)

    def draw_ghosts(
        self,
        snapshot: GameSnapshot,
        visual_positions: list[tuple[float, float]] | None = None,
        frozen_time: int | None = None,
    ) -> None:
        now = (
            pygame.time.get_ticks()
            if frozen_time is None
            else frozen_time
        )

        for index in range(len(snapshot.ghosts)):
            sprite = self.get_ghost_sprite(
                index,
                snapshot,
                now,
            )

            if visual_positions is not None:
                smooth_row, smooth_col = visual_positions[index]
            else:
                smooth_row, smooth_col = (
                    self.animation.get_ghost_visual_position(
                        index,
                        snapshot,
                    )
                )

            rect = self.get_sprite_rect(
                sprite,
                smooth_row,
                smooth_col,
            )

            self.screen.blit(sprite, rect)

    def freeze_pacman_frame(self, now: int) -> None:
        self.death_frame_time = now

    def reset_pacman_frame(self) -> None:
        self.death_frame_time = None

    def apply_death_effect(
        self,
        sprite: pygame.Surface,
    ) -> pygame.Surface:
        sprite = sprite.convert_alpha()

        width, height = sprite.get_size()
        grid_size = self.death_animation.grid_size

        for row, col in self.death_animation.get_removed_blocks():
            x1 = col * width // grid_size
            y1 = row * height // grid_size

            x2 = (col + 1) * width // grid_size
            y2 = (row + 1) * height // grid_size

            sprite.fill(
                (0, 0, 0, 0),
                pygame.Rect(x1, y1, x2 - x1, y2 - y1),
            )

        return sprite
