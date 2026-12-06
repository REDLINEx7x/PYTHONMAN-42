import pygame
from .base_screen import BaseScreen
from engine.gameengine import Engine


class ResultScreen(BaseScreen):

    """Display victory or defeat with the final score and Continue button."""

    def draw(
        self,
        won: bool,
        engine: Engine,
    ) -> pygame.Rect:
        """Display a centered arcade-style game result screen."""

        screen_width, screen_height = self.screen.get_size()

        gold = (255, 216, 75)
        white = (230, 235, 255)
        muted = (143, 169, 223)

        if won:
            message = "GAME WON"
            subtitle = "THE MAZE IS YOURS!"
            accent = (62, 220, 154)
            button_color = (21, 45, 42)
        else:
            message = "GAME OVER"
            subtitle = "THE MAZE WINS THIS ROUND"
            accent = (255, 89, 107)
            button_color = (38, 26, 44)

        title_font = pygame.font.Font(None, 75)
        subtitle_font = pygame.font.Font(None, 27)
        label_font = pygame.font.Font(None, 29)
        score_font = pygame.font.Font(None, 90)
        button_font = pygame.font.Font(None, 29)

        # Main result panel
        panel_width = min(550, screen_width - 40)
        panel_height = min(440, screen_height - 60)

        panel = pygame.Rect(
            (screen_width - panel_width) // 2,
            (screen_height - panel_height) // 2,
            panel_width,
            panel_height,
        )

        # Dark translucent panel
        overlay = pygame.Surface(
            (panel_width, panel_height),
            pygame.SRCALPHA,
        )
        overlay.fill((8, 13, 28, 235))
        self.screen.blit(overlay, panel.topleft)

        pygame.draw.rect(
            self.screen,
            accent,
            panel,
            3,
            border_radius=12,
        )

        # Decorative top line
        pygame.draw.line(
            self.screen,
            accent,
            (panel.x + 30, panel.y + 18),
            (panel.right - 30, panel.y + 18),
            2,
        )

        # Result icon
        icon_y = panel.y + 75

        if won:
            # Gold trophy cup
            cup = pygame.Rect(
                panel.centerx - 25,
                icon_y - 20,
                50,
                35,
            )
            pygame.draw.rect(
                self.screen,
                gold,
                cup,
                border_radius=6,
            )
            pygame.draw.rect(
                self.screen,
                gold,
                (panel.centerx - 5, icon_y + 15, 10, 17),
            )
            pygame.draw.rect(
                self.screen,
                gold,
                (panel.centerx - 24, icon_y + 32, 48, 7),
                border_radius=3,
            )

        else:
            # Red ghost-like icon
            pygame.draw.circle(
                self.screen,
                accent,
                (panel.centerx, icon_y),
                26,
            )
            pygame.draw.rect(
                self.screen,
                accent,
                (panel.centerx - 26, icon_y, 52, 25),
            )

            for offset in (-17, 0, 17):
                pygame.draw.circle(
                    self.screen,
                    (8, 13, 28),
                    (panel.centerx + offset, icon_y + 24),
                    8,
                )

            for offset in (-10, 10):
                pygame.draw.circle(
                    self.screen,
                    white,
                    (panel.centerx + offset, icon_y - 3),
                    5,
                )

        # Main title
        title = title_font.render(message, True, accent)
        self.screen.blit(
            title,
            title.get_rect(
                center=(panel.centerx, panel.y + 155)
            ),
        )

        # Subtitle
        subtitle_text = subtitle_font.render(
            subtitle,
            True,
            muted,
        )
        self.screen.blit(
            subtitle_text,
            subtitle_text.get_rect(
                center=(panel.centerx, panel.y + 195)
            ),
        )

        # Separator
        pygame.draw.line(
            self.screen,
            (69, 101, 162),
            (panel.x + 45, panel.y + 225),
            (panel.right - 45, panel.y + 225),
            2,
        )

        # Final score label
        score_label = label_font.render(
            "FINAL SCORE",
            True,
            white,
        )
        self.screen.blit(
            score_label,
            score_label.get_rect(
                center=(panel.centerx, panel.y + 260)
            ),
        )

        # Final score value
        score = score_font.render(
            str(engine.score),
            True,
            gold,
        )
        self.screen.blit(
            score,
            score.get_rect(
                center=(panel.centerx, panel.y + 315)
            ),
        )

        # Continue button
        button = pygame.Rect(
            panel.centerx - 165,
            panel.y + 360,
            330,
            52,
        )

        # Store rectangle for mouse click handling
        result_continue_button_rect = button

        # Detect mouse hover
        mouse_pos = pygame.mouse.get_pos()
        hovered = button.collidepoint(mouse_pos)

        if hovered:
            if won:
                current_color = (35, 85, 65)
                current_border = (130, 255, 190)
            else:
                current_color = (65, 45, 55)
                current_border = (255, 180, 190)
        else:
            current_color = button_color
            current_border = accent

        # Draw button using hover-dependent colors
        pygame.draw.rect(
            self.screen,
            current_color,
            button,
            border_radius=8,
        )
        pygame.draw.rect(
            self.screen,
            current_border,
            button,
            2,
            border_radius=8,
        )

        button_text = button_font.render(
            "[ ENTER ]  CONTINUE",
            True,
            gold,
        )
        self.screen.blit(
            button_text,
            button_text.get_rect(center=button.center),
        )

        return result_continue_button_rect
