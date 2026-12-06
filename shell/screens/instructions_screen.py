import pygame
from .base_screen import BaseScreen


class InstructionsScreen(BaseScreen):

    """Display the mission, movement controls, and special abilities."""

    def draw(
        self,
        pacman_sprite: pygame.Surface,
        ghost_sprites: list[pygame.Surface],
    ) -> None:
        """Draw the arcade mission briefing screen."""

        screen_width, screen_height = self.screen.get_size()

        gold = (255, 216, 75)
        blue = (75, 126, 255)
        white = (230, 235, 255)
        muted = (143, 169, 223)
        panel_color = (25, 36, 64)
        inner_color = (17, 27, 50)

        green = (96, 232, 165)
        ice_blue = (128, 201, 255)

        title_font = pygame.font.Font(None, 68)
        subtitle_font = pygame.font.Font(None, 25)
        section_font = pygame.font.Font(None, 31)
        body_font = pygame.font.Font(None, 25)
        small_font = pygame.font.Font(None, 23)
        key_font = pygame.font.Font(None, 28)

        # Main heading
        title = title_font.render("MISSION BRIEFING", True, gold)
        self.screen.blit(
            title,
            title.get_rect(center=(screen_width // 2, 100)),
        )

        subtitle = subtitle_font.render(
            "WELCOME TO PAC-MAN-42",
            True,
            (133, 169, 255),
        )
        self.screen.blit(
            subtitle,
            subtitle.get_rect(center=(screen_width // 2, 160)),
        )

        # Main container
        panel_width = min(800, screen_width - 60)
        panel_height = 690

        panel = pygame.Rect(
            (screen_width - panel_width) // 2,
            205,
            panel_width,
            panel_height,
        )

        pygame.draw.rect(self.screen, panel_color, panel)
        pygame.draw.rect(self.screen, blue, panel, 3)

        pygame.draw.rect(
            self.screen,
            (125, 175, 255),
            (panel.x + 5, panel.y + 5, panel.width - 10, 2),
        )

        left = panel.x + 35
        right = panel.right - 35

        mission_y = panel.y + 25

        pacman = pygame.transform.scale(
            pacman_sprite,
            (65, 65),
        )
        self.screen.blit(
            pacman,
            pacman.get_rect(center=(left + 35, mission_y + 45)),
        )

        mission_title = section_font.render(
            "YOUR MISSION", True, gold
        )
        self.screen.blit(
            mission_title,
            (left + 90, mission_y + 3),
        )

        mission_lines = [
            "Collect Pac-Gums to earn points and clear the maze.",
            "Avoid ghosts, or eat Super Pac-Gums to fight back!",
            "Complete all levels to win the game.",
        ]

        for index, line in enumerate(mission_lines):
            text = body_font.render(line, True, white)
            self.screen.blit(
                text,
                (left + 90, mission_y + 35 + index * 24),
            )

        # Decorative ghost and Super Pac-Gum
        ghost = pygame.transform.scale(
            ghost_sprites[0],
            (42, 42),
        )
        self.screen.blit(
            ghost,
            ghost.get_rect(center=(right - 25, mission_y + 20)),
        )

        pygame.draw.circle(
            self.screen,
            gold,
            (right - 25, mission_y + 76),
            8,
        )

        pygame.draw.line(
            self.screen,
            (69, 101, 162),
            (left, mission_y + 112),
            (right, mission_y + 112),
            2,
        )

        # Movement controls
        movement_y = mission_y + 130

        movement_title = section_font.render(
            "MOVEMENT CONTROLS", True, gold
        )
        self.screen.blit(
            movement_title,
            (left, movement_y),
        )

        key_size = 43
        key_gap = 6

        def draw_key(label: str, center_x: int, y: int) -> None:
            """
            Draw a labeled keyboard key centered at the requested position.
            """
            rect = pygame.Rect(
                center_x - key_size // 2,
                y,
                key_size,
                key_size,
            )

            pygame.draw.rect(
                self.screen,
                (49, 75, 136),
                rect,
                border_radius=6,
            )
            pygame.draw.rect(
                self.screen,
                (117, 160, 255),
                rect,
                2,
                border_radius=6,
            )

            key_text = key_font.render(label, True, white)
            self.screen.blit(
                key_text,
                key_text.get_rect(center=rect.center),
            )

        # Arrow keys
        arrows_x = panel.centerx - 160
        keyboard_y = movement_y + 55

        arrow_title = small_font.render(
            "ARROW KEYS", True, muted
        )
        self.screen.blit(
            arrow_title,
            arrow_title.get_rect(
                center=(arrows_x, keyboard_y - 20)
            ),
        )

        draw_key("^", arrows_x, keyboard_y)

        for index, label in enumerate(("<", "v", ">")):
            draw_key(
                label,
                arrows_x + (index - 1) * (key_size + key_gap),
                keyboard_y + key_size + key_gap,
            )

        # WASD keys
        wasd_x = panel.centerx + 160

        wasd_title = small_font.render(
            "WASD", True, muted
        )
        self.screen.blit(
            wasd_title,
            wasd_title.get_rect(
                center=(wasd_x, keyboard_y - 20)
            ),
        )

        draw_key("W", wasd_x, keyboard_y)

        for index, label in enumerate(("A", "S", "D")):
            draw_key(
                label,
                wasd_x + (index - 1) * (key_size + key_gap),
                keyboard_y + key_size + key_gap,
            )

        pygame.draw.line(
            self.screen,
            (69, 101, 162),
            (left, movement_y + 160),
            (right, movement_y + 160),
            2,
        )

        # Bottom cards
        cards_y = movement_y + 178
        card_gap = 18
        card_width = (panel_width - 70 - card_gap) // 2
        card_height = 325

        pause_card = pygame.Rect(
            left, cards_y, card_width, card_height
        )

        abilities_card = pygame.Rect(
            left + card_width + card_gap,
            cards_y,
            card_width,
            card_height,
        )

        for card in (pause_card, abilities_card):
            pygame.draw.rect(
                self.screen,
                inner_color,
                card,
                border_radius=8,
            )
            pygame.draw.rect(
                self.screen,
                (69, 101, 162),
                card,
                2,
                border_radius=8,
            )

        # Game controls
        pause_title = section_font.render(
            "GAME CONTROLS", True, gold
        )
        self.screen.blit(
            pause_title,
            (pause_card.x + 20, pause_card.y + 18),
        )

        pause_lines = [
            "[P]    Pause / Resume",
            "[ESC]  Return to Main Menu",
        ]

        for index, line in enumerate(pause_lines):
            text = body_font.render(line, True, white)
            self.screen.blit(
                text,
                (pause_card.x + 20, pause_card.y + 65 + index * 35),
            )

        # Mouse controls separator
        pygame.draw.line(
            self.screen,
            (69, 101, 162),
            (pause_card.x + 20, pause_card.y + 145),
            (pause_card.right - 20, pause_card.y + 145),
            2,
        )

        # Mouse controls
        mouse_title = section_font.render(
            "MOUSE CONTROLS", True, gold
        )
        self.screen.blit(
            mouse_title,
            (pause_card.x + 20, pause_card.y + 165),
        )

        mouse_lines = [
            "Left-click any cheat in the",
            "Power Panel to activate it.",
            "Use keys 1-6 or your mouse.",
        ]

        for index, line in enumerate(mouse_lines):
            text = body_font.render(line, True, ice_blue)
            self.screen.blit(
                text,
                (
                    pause_card.x + 20,
                    pause_card.y + 210 + index * 28,
                ),
            )

        # Special abilities
        abilities_title = section_font.render(
            "SPECIAL ABILITIES", True, gold
        )
        self.screen.blit(
            abilities_title,
            (abilities_card.x + 20, abilities_card.y + 18),
        )

        abilities = [
            ("[1]  Invincibility ON/OFF", green),
            ("[2]  Freeze Ghosts ON/OFF", ice_blue),
            ("[3]  Speed Boost ON/OFF", gold),
            ("[4]  Skip Current Level", (255, 145, 100)),
            ("[5]  Extra Life +1", (255, 110, 155)),
            ("[6]  Reset Cheats", (190, 135, 255)),
        ]

        for index, (label, color) in enumerate(abilities):
            text = body_font.render(label, True, color)
            self.screen.blit(
                text,
                (
                    abilities_card.x + 20,
                    abilities_card.y + 62 + index * 28,
                ),
            )

        # Reset cheats explanation
        pygame.draw.line(
            self.screen,
            (69, 101, 162),
            (abilities_card.x + 20, abilities_card.y + 240),
            (abilities_card.right - 20, abilities_card.y + 240),
            2,
        )

        reset_lines = [
            "Reset disables all active cheats",
            "and removes extra lives above 3.",
        ]

        for index, line in enumerate(reset_lines):
            text = small_font.render(line, True, muted)
            self.screen.blit(
                text,
                (
                    abilities_card.x + 20,
                    abilities_card.y + 255 + index * 24,
                ),
            )

        # Footer
        footer = small_font.render(
            "[ESC]  BACK TO MENU", True, (132, 149, 188)
        )
        self.screen.blit(
            footer,
            footer.get_rect(
                center=(screen_width // 2, panel.bottom + 40)
            ),
        )
