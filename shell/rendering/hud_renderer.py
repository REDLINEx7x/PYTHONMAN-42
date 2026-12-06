import pygame
from .layout import GameLayout


class HUDRenderer:
    """Draw score, lives, level, timer, and control hints."""

    def __init__(
        self,
        screen: pygame.Surface,
        layout: GameLayout,
    ) -> None:
        """Store the surface and shared maze layout for HUD placement."""
        self.screen = screen
        self.layout = layout

    def draw_hud(
        self,
        score: int,
        lives: int,
        level: int,
        time_left: int,
        status: str = "PLAYING",
    ) -> None:
        """Draw score, lives, level, nonnegative time, and status boxes."""
        screen_width = self.screen.get_width()

        margin = 30
        gap = 12
        box_height = 70
        box_width = (screen_width - 2 * margin - 4 * gap) // 5

        values = [
            ("SCORE", f"{score}"),
            ("LIVES", str(lives)),
            ("LEVEL", f"{level:02d}"),
            ("TIME", f"{max(0, time_left)}s"),
            ("STATUS", status),
        ]

        label_font = pygame.font.Font(None, 25)
        value_font = pygame.font.Font(None, 35)

        for index, (label, value) in enumerate(values):
            x = margin + index * (box_width + gap)
            y = 20

            rect = pygame.Rect(x, y, box_width, box_height)

            pygame.draw.rect(
                self.screen,
                (25, 36, 64),
                rect,
            )

            pygame.draw.rect(
                self.screen,
                (75, 126, 255),
                rect,
                3,
            )

            pygame.draw.rect(
                self.screen,
                (125, 175, 255),
                (x + 5, y + 5, box_width - 10, 2),
            )

            label_surface = label_font.render(
                label, True, (158, 196, 255)
            )
            value_surface = value_font.render(
                value, True, (255, 216, 75)
            )

            label_rect = label_surface.get_rect(
                center=(rect.centerx, y + 20)
            )
            value_rect = value_surface.get_rect(
                center=(rect.centerx, y + 48)
            )

            self.screen.blit(label_surface, label_rect)
            self.screen.blit(value_surface, value_rect)

    def draw_controls_bar(self) -> None:
        # Position below the maze
        """Draw pause and return-to-menu shortcuts beneath the maze."""
        bar_width = min(520, self.layout.maze_box_width)
        bar_height = 36

        x = self.layout.maze_box_x + (
            self.layout.maze_box_width - bar_width
        ) // 2
        y = (
            self.layout.maze_box_y
            + self.layout.maze_box_height
            + 18
        )

        bar = pygame.Rect(
            x, y, bar_width, bar_height
        )

        # HUD-style background and border
        pygame.draw.rect(
            self.screen, (25, 36, 64), bar
        )
        pygame.draw.rect(
            self.screen, (75, 126, 255), bar, 2
        )
        pygame.draw.rect(
            self.screen,
            (125, 175, 255),
            (x + 5, y + 4, bar_width - 10, 1),
        )

        font = pygame.font.Font(None, 22)

        # Small keyboard shortcuts
        controls = [
            ("P", "PAUSE"),
            ("ESC", "RETURN TO MENU"),
        ]

        centers = [
            x + bar_width // 4,
            x + 3 * bar_width // 4,
        ]

        for (key, label), center_x in zip(
            controls, centers
        ):
            key_surface = font.render(
                f"[{key}]", True, (255, 216, 75)
            )
            label_surface = font.render(
                label, True, (230, 235, 255)
            )

            total_width = (
                key_surface.get_width()
                + 8
                + label_surface.get_width()
            )

            start_x = center_x - total_width // 2

            self.screen.blit(
                key_surface,
                (
                    start_x,
                    y + (bar_height - key_surface.get_height()) // 2,
                ),
            )
            self.screen.blit(
                label_surface,
                (
                    start_x + key_surface.get_width() + 8,
                    y + (bar_height - label_surface.get_height()) // 2,
                ),
            )
