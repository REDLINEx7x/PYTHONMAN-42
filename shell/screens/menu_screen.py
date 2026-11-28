import pygame
from .base_screen import BaseScreen


class MenuScreen(BaseScreen):

    def draw(
        self,
        selected_option: int,
        pacman_sprite: pygame.Surface,
        ghost_sprites: list[pygame.Surface],
    ) -> list[pygame.Rect]:
        screen_width, screen_height = self.screen.get_size()

        # self.screen.fill((8, 12, 24))

        title_font = pygame.font.Font(None, 88)
        subtitle_font = pygame.font.Font(None, 27)
        menu_font = pygame.font.Font(None, 36)
        footer_font = pygame.font.Font(None, 23)

        title = title_font.render(
            "PYTHONMAN-42", True, (255, 216, 75)
        )
        title_rect = title.get_rect(
            center=(screen_width // 2, screen_height // 5)
        )
        self.screen.blit(title, title_rect)

        subtitle = subtitle_font.render(
            "A CLASSIC ARCADE ADVENTURE",
            True,
            (133, 169, 255),
        )
        self.screen.blit(
            subtitle,
            subtitle.get_rect(
                center=(screen_width // 2, title_rect.bottom + 20)
            ),
        )

        # Decorative Pac-Man
        pacman = pygame.transform.scale(
            pacman_sprite,
            (95, 95),
        )
        self.screen.blit(
            pacman,
            pacman.get_rect(
                center=(screen_width // 2 - 115, screen_height // 3)
            ),
        )

        for index in range(3):
            pygame.draw.circle(
                self.screen,
                (255, 255, 255),
                (
                    screen_width // 2 - 30 + index * 40,
                    screen_height // 3,
                ),
                5,
            )

        ghost = pygame.transform.scale(
            ghost_sprites[0],
            (85, 85),
        )
        self.screen.blit(
            ghost,
            ghost.get_rect(
                center=(screen_width // 2 + 150, screen_height // 3)
            ),
        )

        # Menu container
        menu_width = min(460, screen_width - 60)
        item_height = 62
        item_gap = 12
        padding = 22

        menu_height = (
            4 * item_height + 3 * item_gap + 2 * padding
        )

        menu_x = (screen_width - menu_width) // 2
        menu_y = int(screen_height * 0.45)

        container = pygame.Rect(
            menu_x, menu_y, menu_width, menu_height
        )

        pygame.draw.rect(
            self.screen, (25, 36, 64), container
        )
        pygame.draw.rect(
            self.screen, (75, 126, 255), container, 3
        )
        pygame.draw.rect(
            self.screen,
            (125, 175, 255),
            (menu_x + 5, menu_y + 5, menu_width - 10, 2),
        )

        options = [
            "START GAME",
            "HIGH SCORES",
            "INSTRUCTIONS",
            "QUIT GAME",
        ]

        # Save actual visible button rectangles
        menu_rects = []

        for index, option in enumerate(options):
            item_rect = pygame.Rect(
                menu_x + padding,
                menu_y + padding + index * (item_height + item_gap),
                menu_width - 2 * padding,
                item_height,
            )

            menu_rects.append(item_rect)

            selected = index == selected_option

            background = (
                (49, 75, 136) if selected else (17, 27, 50)
            )
            border = (
                (255, 216, 75) if selected else (69, 101, 162)
            )
            text_color = (
                (255, 216, 75) if selected else (230, 235, 255)
            )

            pygame.draw.rect(
                self.screen, background, item_rect
            )
            pygame.draw.rect(
                self.screen, border, item_rect, 2
            )

            text = menu_font.render(
                option, True, text_color
            )
            self.screen.blit(
                text,
                text.get_rect(center=item_rect.center),
            )

            if selected:
                arrow = menu_font.render(
                    ">", True, (255, 216, 75)
                )
                self.screen.blit(
                    arrow,
                    (
                        item_rect.x + 15,
                        item_rect.centery
                        - arrow.get_height() // 2,
                    ),
                )

        footer = footer_font.render(
            "UP / DOWN - NAVIGATE    ENTER - SELECT",
            True,
            (132, 149, 188),
        )
        self.screen.blit(
            footer,
            footer.get_rect(
                center=(screen_width // 2, screen_height - 160)
            ),
        )

        return menu_rects
