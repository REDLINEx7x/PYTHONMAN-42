import pygame
from .layout import GameLayout
from engine.gameengine import MAX_LIVES


class CheatPanel:
    """Draw cheat states and expose clickable ability rows."""

    def __init__(
        self,
        screen: pygame.Surface,
        layout: GameLayout,
    ) -> None:
        """
        Store the target surface and layout with initially empty hit
        regions.
        """
        self.screen = screen
        self.layout = layout
        self.cheat_rects: dict[int, pygame.Rect] = {}

    def get_clicked_cheat(
        self,
        position: tuple[int, int],
    ) -> int | None:
        """Return the ability number under a position, or None."""
        for key, rect in self.cheat_rects.items():
            if rect.collidepoint(position):
                return key

        return None

    def draw_cheat_panel(
        self,
        invincible: bool,
        freeze: bool,
        speed: bool,
        lives: int,
    ) -> None:
        """Draw ability labels and states, refreshing their click regions."""
        screen_width, _ = self.screen.get_size()

        # Same dimensions and alignment as STATUS
        margin = 30
        gap = 12
        panel_width = (
            screen_width - 2 * margin - 4 * gap
        ) // 5

        panel_height = self.layout.maze_box_height

        x = margin + 4 * (panel_width + gap)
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
        name_font = pygame.font.Font(None, 29)
        state_font = pygame.font.Font(None, 25)

        title = title_font.render(
            "POWER PANEL", True, (255, 216, 75)
        )
        self.screen.blit(
            title,
            title.get_rect(center=(panel.centerx, y + 25)),
        )

        # Status colors
        active_color = (73, 229, 139)
        off_color = (135, 144, 163)
        ready_color = (255, 216, 75)

        cheats = [
            (
                "1",
                "INVINCIBLE",
                "ACTIVE" if invincible else "OFF",
                active_color if invincible else off_color,
            ),
            (
                "2",
                "FREEZE GHOSTS",
                "ACTIVE" if freeze else "OFF",
                active_color if freeze else off_color,
            ),
            (
                "3",
                "SPEED BOOST",
                "ACTIVE" if speed else "OFF",
                active_color if speed else off_color,
            ),
            (
                "4",
                "SKIP LEVEL",
                "READY",
                ready_color,
            ),
            (
                "5",
                "EXTRA LIFE",
                "READY" if lives < MAX_LIVES else "MAX",
                ready_color if lives < MAX_LIVES else off_color,
            ),
            (
                "6",
                "RESET CHEATS",
                "READY",
                ready_color,
            ),
        ]

        # Distribute cheats vertically inside the panel
        content_top = y + 55
        content_height = max(1, panel_height - 65)
        row_spacing = content_height / len(cheats)
        self.cheat_rects.clear()
        mouse_position = pygame.mouse.get_pos()
        for index, (
            key, name, status_text, status_color
        ) in enumerate(cheats):

            row_y = int(
                content_top + (index + 0.5) * row_spacing - 23
            )
            click_rect = pygame.Rect(
                x + 10,
                int(content_top + index * row_spacing),
                panel_width - 20,
                max(1, int(row_spacing)),
            )

            self.cheat_rects[int(key)] = click_rect

            # Highlight the row when the mouse is over it
            if click_rect.collidepoint(mouse_position):
                pygame.draw.rect(
                    self.screen,
                    (40, 53, 85),
                    click_rect,
                    border_radius=5,
                )
            key_rect = pygame.Rect(
                x + 15, row_y, 40, 40
            )

            pygame.draw.rect(
                self.screen, (52, 71, 108), key_rect
            )
            pygame.draw.rect(
                self.screen, (107, 145, 255), key_rect, 2
            )

            key_surface = name_font.render(
                key, True, (255, 255, 255)
            )

            self.screen.blit(
                key_surface,
                key_surface.get_rect(center=key_rect.center),
            )

            name_surface = name_font.render(
                name, True, (255, 255, 255)
            )

            status_surface = state_font.render(
                status_text, True, status_color
            )

            self.screen.blit(
                name_surface, (x + 70, row_y)
            )
            self.screen.blit(
                status_surface, (x + 70, row_y + 27)
            )
