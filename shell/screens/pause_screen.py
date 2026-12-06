import pygame
from .base_screen import BaseScreen


class PauseScreen(BaseScreen):

    """Display pause status and keyboard instructions over the game."""

    def draw(self) -> None:
        """Dim the current surface and draw pause and return instructions."""
        screen_width, screen_height = self.screen.get_size()

        # Dark transparent overlay covering the screen
        overlay = pygame.Surface(
            (screen_width, screen_height),
            pygame.SRCALPHA,
        )
        overlay.fill((0, 0, 0, 165))
        self.screen.blit(overlay, (0, 0))

        # Centered pause panel
        panel_width = min(460, screen_width - 40)
        panel_height = min(300, screen_height - 40)

        panel = pygame.Rect(
            (screen_width - panel_width) // 2,
            (screen_height - panel_height) // 2,
            panel_width,
            panel_height,
        )

        pygame.draw.rect(
            self.screen, (25, 36, 64), panel
        )
        pygame.draw.rect(
            self.screen, (75, 126, 255), panel, 3
        )
        pygame.draw.rect(
            self.screen,
            (125, 175, 255),
            (
                panel.x + 5,
                panel.y + 5,
                panel.width - 10,
                2,
            ),
        )

        # Fonts
        title_font = pygame.font.Font(None, 52)
        icon_font = pygame.font.Font(None, 65)
        text_font = pygame.font.Font(None, 28)

        # PAUSED title
        title = title_font.render(
            "PAUSED", True, (255, 216, 75)
        )
        self.screen.blit(
            title,
            title.get_rect(
                center=(panel.centerx, panel.y + 55)
            ),
        )

        # Pause symbol
        icon = icon_font.render(
            "II", True, (255, 216, 75)
        )
        self.screen.blit(
            icon,
            icon.get_rect(
                center=(panel.centerx, panel.y + 125)
            ),
        )

        # Resume instruction
        resume = text_font.render(
            "Press P to Resume",
            True,
            (255, 255, 255),
        )
        self.screen.blit(
            resume,
            resume.get_rect(
                center=(panel.centerx, panel.y + 195)
            ),
        )

        # Return instruction
        return_text = text_font.render(
            "Press ESC to Return to Menu",
            True,
            (255, 216, 75),
        )
        self.screen.blit(
            return_text,
            return_text.get_rect(
                center=(panel.centerx, panel.y + 240)
            ),
        )
