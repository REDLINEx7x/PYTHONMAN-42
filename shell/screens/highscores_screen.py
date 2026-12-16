import pygame
from .base_screen import BaseScreen
from shell.highscores import HighscoreManager


class HighscoresScreen(BaseScreen):

    """Display the leaderboard podium and remaining top-ten entries."""

    def draw(
        self,
        highscore_manager: HighscoreManager,
        podium_icons: list[pygame.Surface],
    ) -> None:
        """
        Draw up to ten sorted scores, podium icons, and an empty-list
        fallback.
        """
        screen_width = self.screen.get_width()

        # Actual saved scores, highest first
        scores = sorted(
            highscore_manager.scores,
            key=lambda entry: int(entry["score"]),
            reverse=True,
        )[:10]

        # Colors
        gold = (255, 216, 75)
        silver = (201, 213, 233)
        bronze = (243, 173, 118)
        blue = (75, 126, 255)
        white = (235, 240, 255)

        # Fonts
        title_font = pygame.font.Font(None, 68)
        subtitle_font = pygame.font.Font(None, 25)
        name_font = pygame.font.Font(None, 27)
        score_font = pygame.font.Font(None, 29)
        rank_font = pygame.font.Font(None, 55)
        section_font = pygame.font.Font(None, 28)
        row_font = pygame.font.Font(None, 25)
        footer_font = pygame.font.Font(None, 24)

        # Main title
        title = title_font.render(
            "HALL OF FAME", True, gold
        )
        title_rect = title.get_rect(
            center=(screen_width // 2, 115)
        )
        self.screen.blit(title, title_rect)

        subtitle = subtitle_font.render(
            "THE LEGENDS OF PAC-MAN-42",
            True,
            (133, 169, 255),
        )
        self.screen.blit(
            subtitle,
            subtitle.get_rect(
                center=(screen_width // 2, 160)
            ),
        )

        # Main leaderboard container
        board_width = min(850, screen_width - 60)
        board_height = 650

        board = pygame.Rect(
            (screen_width - board_width) // 2,
            205,
            board_width,
            board_height,
        )

        pygame.draw.rect(
            self.screen, (25, 36, 64), board
        )
        pygame.draw.rect(
            self.screen, blue, board, 3
        )
        pygame.draw.rect(
            self.screen,
            (125, 175, 255),
            (board.x + 5, board.y + 5, board.width - 10, 2),
        )

        if not scores:
            empty_font = pygame.font.Font(None, 40)
            empty = empty_font.render(
                "NO CHAMPIONS YET", True, gold
            )
            self.screen.blit(
                empty,
                empty.get_rect(center=board.center),
            )

        else:
            # Top three podium positions:
            # 2nd on left, 1st in center, 3rd on right
            podium_order = [
                (1, silver, 105),
                (0, gold, 150),
                (2, bronze, 75),
            ]

            podium_area_top = board.y + 35
            podium_bottom = board.y + 265

            column_width = board.width // 3

            for column, (score_index, color, height) in enumerate(
                podium_order
            ):
                if score_index >= len(scores):
                    continue

                entry = scores[score_index]

                center_x = (
                    board.x
                    + column * column_width
                    + column_width // 2
                )

                podium_width = column_width - 24

                podium_rect = pygame.Rect(
                    center_x - podium_width // 2,
                    podium_bottom - height,
                    podium_width,
                    height,
                )

                # Podium background
                podium_color = (
                    (81, 68, 34)
                    if score_index == 0
                    else (38, 57, 85)
                    if score_index == 1
                    else (68, 51, 43)
                )

                # Rounded top corners, square bottom corners
                pygame.draw.rect(
                    self.screen,
                    podium_color,
                    podium_rect,
                    border_top_left_radius=25,
                    border_top_right_radius=25,
                    border_bottom_left_radius=0,
                    border_bottom_right_radius=0,
                )

                # Rounded podium border
                pygame.draw.rect(
                    self.screen,
                    color,
                    podium_rect,
                    2,
                    border_top_left_radius=25,
                    border_top_right_radius=25,
                    border_bottom_left_radius=0,
                    border_bottom_right_radius=0,
                )
                # Rank number
                rank = rank_font.render(
                    str(score_index + 1),
                    True,
                    color,
                )
                self.screen.blit(
                    rank,
                    rank.get_rect(center=podium_rect.center),
                )

                # First place stays at the top.
                # Second and third place move closer to their podiums.
                if score_index == 0:
                    name_y = podium_area_top + 30
                    score_y = podium_area_top + 65
                else:
                    name_y = podium_rect.top - 55
                    score_y = podium_rect.top - 25

                # Player name
                player_name = name_font.render(
                    str(entry["name"])[:16].upper(),
                    True,
                    color,
                )
                if player_name.get_width() > podium_width:
                    player_name = pygame.transform.smoothscale(
                        player_name,
                        (podium_width, player_name.get_height()),
                    )
                self.screen.blit(
                    player_name,
                    player_name.get_rect(
                        center=(center_x, name_y)
                    ),
                )

                # Player score
                player_score = score_font.render(
                    f'{int(entry["score"]):,}',
                    True,
                    white,
                )

                self.screen.blit(
                    player_score,
                    player_score.get_rect(
                        center=(center_x, score_y)
                    ),
                )
                # Crown for 1st, medals for 2nd and 3rd
                icon = pygame.transform.smoothscale(
                    podium_icons[score_index],
                    (52, 52),
                )

                # Position icons above each player's name
                if score_index == 0:
                    icon_y = podium_area_top - 5
                else:
                    icon_y = podium_rect.top - 95

                icon_rect = icon.get_rect(
                    center=(center_x, icon_y)
                )
                self.screen.blit(icon, icon_rect)
            # Other legends section
            other_scores = scores[3:]

            section_y = podium_bottom + 35

            section_title = section_font.render(
                "OTHER LEGENDS", True, (143, 169, 223)
            )
            self.screen.blit(
                section_title,
                (
                    board.x + 35,
                    section_y,
                ),
            )

            pygame.draw.line(
                self.screen,
                (69, 101, 162),
                (board.x + 30, section_y + 35),
                (board.right - 30, section_y + 35),
                2,
            )

            # Automatically fit remaining players
            rows_top = section_y + 48
            rows_bottom = board.bottom - 20

            if other_scores:
                available_height = max(
                    1, rows_bottom - rows_top
                )
                row_height = min(
                    40,
                    available_height // len(other_scores),
                )

                for index, entry in enumerate(
                    other_scores, start=4
                ):
                    y = rows_top + (index - 4) * row_height

                    row_rect = pygame.Rect(
                        board.x + 30,
                        y,
                        board.width - 60,
                        max(1, row_height - 4),
                    )

                    pygame.draw.rect(
                        self.screen,
                        (17, 27, 50),
                        row_rect,
                    )

                    rank_text = row_font.render(
                        f"{index:02d}",
                        True,
                        white,
                    )
                    name_text = row_font.render(
                        str(entry["name"])[:20].upper(),
                        True,
                        white,
                    )
                    score_text = row_font.render(
                        f'{int(entry["score"]):,}',
                        True,
                        white,
                    )

                    text_y = (
                        row_rect.centery
                        - rank_text.get_height() // 2
                    )

                    self.screen.blit(
                        rank_text,
                        (row_rect.x + 15, text_y),
                    )
                    self.screen.blit(
                        name_text,
                        (row_rect.x + 85, text_y),
                    )
                    self.screen.blit(
                        score_text,
                        (
                            row_rect.right
                            - score_text.get_width()
                            - 15,
                            text_y,
                        ),
                    )

        # Bottom ESC instruction
        footer = footer_font.render(
            "[ESC]  BACK TO MENU",
            True,
            (132, 149, 188),
        )
        self.screen.blit(
            footer,
            footer.get_rect(
                center=(
                    screen_width // 2,
                    board.bottom + 45,
                )
            ),
        )
