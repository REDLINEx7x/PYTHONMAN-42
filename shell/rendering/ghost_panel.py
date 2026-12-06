import pygame
from .layout import GameLayout
from .assets import Assets
from engine.models import Cell
from engine.creatures import GhostState


class GhostPanel:
    """Draw the four ghost identities and their current states."""

    def __init__(
        self,
        screen: pygame.Surface,
        layout: GameLayout,
        assets: Assets,
    ) -> None:
        """
        Store the surface, maze layout, and sprite assets for the radar
        panel.
        """
        self.screen = screen
        self.layout = layout
        self.assets = assets

    def draw_ghost_panel(
        self, ghosts: list[tuple[Cell, Cell, GhostState]],
    ) -> None:
        """
        Draw up to four ghost rows with state-specific sprites and labels.
        """
        screen_width, _ = self.screen.get_size()

        # Same dimensions and alignment as SCORE
        margin = 30
        gap = 12
        panel_width = (
            screen_width - 2 * margin - 4 * gap
        ) // 5

        panel_height = self.layout.maze_box_height // 2

        x = margin
        y = self.layout.maze_box_y

        panel = pygame.Rect(x, y, panel_width, panel_height)

        # Same design as SCORE box
        pygame.draw.rect(
            self.screen, (25, 36, 64), panel
        )
        pygame.draw.rect(
            self.screen, (75, 126, 255), panel, 3
        )
        pygame.draw.rect(
            self.screen,
            (125, 175, 255),
            (x + 5, y + 5, panel_width - 10, 2),
        )

        title_font = pygame.font.Font(None, 36)
        name_font = pygame.font.Font(None, 32)
        state_font = pygame.font.Font(None, 26)

        title = title_font.render(
            "GHOST RADAR", True, (255, 216, 75)
        )
        self.screen.blit(
            title,
            title.get_rect(center=(panel.centerx, y + 25)),
        )

        names = ("RED", "PINK", "CYAN", "ORANGE")

        # Distribute ghosts vertically inside the panel
        content_top = y + 55
        content_height = max(1, panel_height - 65)
        row_spacing = content_height / 4

        for index, (_, __, state) in enumerate(ghosts):
            if index >= len(names):
                break

            row_y = int(
                content_top + (index + 0.5) * row_spacing - 23
            )
            if state == GhostState.FRIGHTENED:
                sprite = self.assets.frightened_sprite
                state_color = (100, 190, 255)
            elif state == GhostState.EATEN:
                sprite = self.assets.eaten_sprite
                state_color = (200, 200, 200)
            else:
                sprite = self.assets.ghost_sprites[index]
                state_color = (255, 180, 90)

            sprite = pygame.transform.scale(
                sprite, (42, 42)
            )
            self.screen.blit(sprite, (x + 18, row_y))

            name = name_font.render(
                names[index], True, (255, 255, 255)
            )
            status = state_font.render(
                state.name, True, state_color
            )

            self.screen.blit(name, (x + 75, row_y))
            self.screen.blit(status, (x + 75, row_y + 26))
