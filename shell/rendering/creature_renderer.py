import pygame
from .layout import GameLayout
from .assets import Assets
from .animation import MovementAnimation
from engine.models import Direction
from engine.creatures import GhostState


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
        self.mouth_animation_speed = 200

    def draw_pacman(
        self,
        row: float,
        col: float,
        direction: Direction,
    ) -> None:
        animation_frame = (
            pygame.time.get_ticks()
            // self.mouth_animation_speed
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

        sprite_size = max(
            1,
            int(min(self.layout.cell_width, self.layout.cell_height)) - 4,
        )

        sprite = pygame.transform.scale(
            image,
            (sprite_size, sprite_size),
        )

        sprite = pygame.transform.rotate(
            sprite,
            angles.get(direction, 0),
        )

        center_x = self.layout.offset_x + round(
            (col + 0.5) * self.layout.cell_width
        )
        center_y = self.layout.offset_y + round(
            (row + 0.5) * self.layout.cell_height
        )

        rect = sprite.get_rect(
            center=(center_x, center_y)
        )

        self.screen.blit(sprite, rect)

    def draw_ghosts(
        self,
        ghosts,
        edible_timer: float,
        move_interval: float,
    ) -> None:
        sprite_size = max(
            1,
            int(min(self.layout.cell_width, self.layout.cell_height)) - 4,
        )

        now = pygame.time.get_ticks()

        for index, (position, state) in enumerate(ghosts):
            normal_sprite = self.assets.ghost_sprites[
                index % len(self.assets.ghost_sprites)
            ]

            if state == GhostState.EATEN:
                image = self.assets.eaten_sprite

            elif state == GhostState.FRIGHTENED:
                if 0 < edible_timer <= 2.0:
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

            sprite = pygame.transform.scale(
                image,
                (sprite_size, sprite_size),
            )

            # Current position from the engine
            current_position = (position.row, position.col)

            # Initialize animation for this ghost
            if index not in self.animation.ghost_target_positions:
                self.animation.ghost_previous_positions[index] = \
                    current_position
                self.animation.ghost_target_positions[index] = current_position
                self.animation.ghost_move_starts[index] = now

            # Detect when the ghost changes tile
            elif current_position != \
                    self.animation.ghost_target_positions[index]:
                previous = self.animation.ghost_target_positions[index]

                distance = (
                    abs(current_position[0] - previous[0])
                    + abs(current_position[1] - previous[1])
                )

                if distance > 1:
                    # Teleport or respawn: move instantly
                    self.animation.ghost_previous_positions[index] = \
                        current_position
                else:
                    # Normal movement: animate one tile
                    self.animation.ghost_previous_positions[index] = previous

                self.animation.ghost_target_positions[index] = current_position
                self.animation.ghost_move_starts[index] = now

            # Calculate animation progress
            elapsed = (
                now - self.animation.ghost_move_starts[index]
            ) / 1000.0

            progress = min(1.0, elapsed / move_interval)

            previous_row, previous_col = (
                self.animation.ghost_previous_positions[index]
            )

            target_row, target_col = (
                self.animation.ghost_target_positions[index]
            )

            # Interpolate between two tiles
            smooth_row = previous_row + (
                target_row - previous_row
            ) * progress

            smooth_col = previous_col + (
                target_col - previous_col
            ) * progress

            # Convert interpolated tile coordinates to pixels
            center_x = self.layout.offset_x + round(
                (smooth_col + 0.5) * self.layout.cell_width
            )

            center_y = self.layout.offset_y + round(
                (smooth_row + 0.5) * self.layout.cell_height
            )

            rect = sprite.get_rect(
                center=(center_x, center_y)
            )

            self.screen.blit(sprite, rect)
