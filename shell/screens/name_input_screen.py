import pygame
from .base_screen import BaseScreen


class NameInputScreen(BaseScreen):

    """Display final score, editable player name, and validation feedback."""

    def draw(
        self,
        final_score: int,
        player_name: str,
        message: str,
        name_cursor_visible: bool,
        name_cursor_last_toggle: int,
    ) -> tuple[bool, int, pygame.Rect]:
        """Draw the arcade-style player name entry screen."""

        screen_width, screen_height = self.screen.get_size()

        gold = (255, 216, 75)
        blue = (75, 126, 255)
        white = (230, 235, 255)
        muted = (143, 169, 223)

        title_font = pygame.font.Font(None, 58)
        subtitle_font = pygame.font.Font(None, 23)
        label_font = pygame.font.Font(None, 27)
        score_font = pygame.font.Font(None, 80)
        input_font = pygame.font.Font(None, 35)
        button_font = pygame.font.Font(None, 28)
        message_font = pygame.font.Font(None, 24)

        # Main centered panel
        panel_width = min(580, screen_width - 40)
        panel_height = min(550, screen_height - 40)

        panel = pygame.Rect(
            (screen_width - panel_width) // 2,
            (screen_height - panel_height) // 2,
            panel_width,
            panel_height,
        )

        # Dark translucent background
        overlay = pygame.Surface(
            (panel_width, panel_height),
            pygame.SRCALPHA,
        )
        overlay.fill((8, 13, 28, 235))
        self.screen.blit(overlay, panel.topleft)

        pygame.draw.rect(
            self.screen,
            blue,
            panel,
            3,
            border_radius=12,
        )

        # Decorative top line
        pygame.draw.line(
            self.screen,
            (125, 175, 255),
            (panel.x + 30, panel.y + 18),
            (panel.right - 30, panel.y + 18),
            2,
        )

        # Player icon
        icon_x = panel.centerx
        icon_y = panel.y + 65

        pygame.draw.circle(
            self.screen,
            gold,
            (icon_x, icon_y - 10),
            14,
        )
        pygame.draw.arc(
            self.screen,
            gold,
            pygame.Rect(
                icon_x - 28,
                icon_y + 5,
                56,
                38,
            ),
            0,
            3.14159,
            5,
        )

        # Main heading
        heading = title_font.render(
            "ENTER YOUR NAME",
            True,
            gold,
        )
        self.screen.blit(
            heading,
            heading.get_rect(
                center=(panel.centerx, panel.y + 145)
            ),
        )

        subtitle = subtitle_font.render(
            "YOUR SCORE DESERVES A PLACE IN HISTORY",
            True,
            muted,
        )
        self.screen.blit(
            subtitle,
            subtitle.get_rect(
                center=(panel.centerx, panel.y + 183)
            ),
        )

        # Separator
        pygame.draw.line(
            self.screen,
            (69, 101, 162),
            (panel.x + 45, panel.y + 208),
            (panel.right - 45, panel.y + 208),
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
                center=(panel.centerx, panel.y + 242)
            ),
        )

        # Score value
        score = score_font.render(
            str(final_score),
            True,
            gold,
        )
        self.screen.blit(
            score,
            score.get_rect(
                center=(panel.centerx, panel.y + 295)
            ),
        )

        # Player name label
        input_width = min(420, panel_width - 60)
        input_x = panel.centerx - input_width // 2

        name_label = label_font.render(
            "PLAYER NAME",
            True,
            (171, 66, 34),
        )
        self.screen.blit(
            name_label,
            (input_x, panel.y + 340),
        )

        # Name input box
        input_rect = pygame.Rect(
            input_x,
            panel.y + 370,
            input_width,
            55,
        )

        pygame.draw.rect(
            self.screen,
            (17, 27, 50),
            input_rect,
            border_radius=7,
        )
        pygame.draw.rect(
            self.screen,
            (117, 160, 255),
            input_rect,
            2,
            border_radius=7,
        )

        # Player name
        name_text = input_font.render(
            player_name,
            True,
            gold,
        )
        self.screen.blit(
            name_text,
            (
                input_rect.x + 15,
                input_rect.centery - name_text.get_height() // 2,
            ),
        )

        # Blinking input cursor
        now = pygame.time.get_ticks()

        if now - name_cursor_last_toggle >= 500:
            name_cursor_visible = not name_cursor_visible
            name_cursor_last_toggle = now

        cursor_x = input_rect.x + 17 + name_text.get_width()

        if name_cursor_visible and cursor_x < input_rect.right - 12:
            pygame.draw.line(
                self.screen,
                gold,
                (cursor_x, input_rect.y + 12),
                (cursor_x, input_rect.bottom - 12),
                2,
            )
        # Save button
        button = pygame.Rect(
            panel.centerx - 165,
            panel.y + 445,
            330,
            45,
        )
        name_input_button_rect = button

        mouse_pos = pygame.mouse.get_pos()
        hovered = button.collidepoint(mouse_pos)

        button_color = (42, 72, 132) if hovered else (24, 41, 77)
        border_color = (150, 190, 255) if hovered else blue

        pygame.draw.rect(
            self.screen,
            button_color,
            button,
            border_radius=7,
        )
        pygame.draw.rect(
            self.screen,
            border_color,
            button,
            2,
            border_radius=7,
        )

        button_text = button_font.render(
            "[ ENTER ]  SAVE SCORE",
            True,
            gold,
        )
        self.screen.blit(
            button_text,
            button_text.get_rect(center=button.center),
        )

        # Return instruction
        return_text = message_font.render(
            "[ ESC ]  RETURN TO MENU",
            True,
            muted,
        )
        self.screen.blit(
            return_text,
            return_text.get_rect(
                center=(panel.centerx, panel.y + 515)
            ),
        )

        # Validation / error message
        if message:
            message_surface = message_font.render(
                message,
                True,
                (255, 100, 100),
            )
            self.screen.blit(
                message_surface,
                message_surface.get_rect(
                    center=(panel.centerx, panel.bottom + 22)
                ),
            )

        return (
            name_cursor_visible,
            name_cursor_last_toggle,
            name_input_button_rect
        )
