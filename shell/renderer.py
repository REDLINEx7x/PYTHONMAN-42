
import pygame
from shell.highscores import HighscoreManager
from shell.config import Config
from shell.rendering.game_renderer import GameRenderer
from mazegenerator import MazeGenerator
from engine.grid import Grid
from engine.gameengine import Engine
from engine.models import Direction
from engine.gameengine import GameState
from pathlib import Path
from engine.gameengine import (
    GHOST_INTERVAL,
    GHOST_EDIBLE_INTERVAL,
)
from engine.snapshot import GameSnapshot

from .screens.menu_screen import MenuScreen
from .screens.highscores_screen import HighscoresScreen
from .screens.instructions_screen import InstructionsScreen
from .screens.pause_screen import PauseScreen
from .screens.result_screen import ResultScreen
from .screens.name_input_screen import NameInputScreen


class Renderer:
    def __init__(self, config: Config) -> None:
        # Initialize pygame
        pygame.init()
        self.is_paused = False
        self.selected_option = 0
        self.name_cursor_visible = True
        self.name_cursor_last_toggle = pygame.time.get_ticks()
        self.name_input_button_rect = None
        self.result_continue_button_rect = None
        self.facing_direction = Direction.EAST
        # Configuration
        self.config = config
        self.podium_icons = [
            pygame.image.load("assets/medals/crown.png"),
            pygame.image.load("assets/medals/silver.png"),
            pygame.image.load("assets/medals/bronze.png"),
        ]

        self.screen = pygame.display.set_mode(
                (0, 0),
                pygame.FULLSCREEN,
                )
        background_dir = (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "backgrounds"
        )

        self.backgrounds = {}

        for screen_name in (
            "menu",
            "highscores",
            "instructions",
            "playing",
            "game_over",
            "game_won",
            "new_player",
        ):
            path = background_dir / f"{screen_name}.png"

            if path.is_file():
                image = pygame.image.load(str(path)).convert()
                self.backgrounds[screen_name] = pygame.transform.smoothscale(
                    image,
                    self.screen.get_size(),
                )
        self.screen_width, self.screen_height = (
            self.screen.get_size()
        )
        pygame.display.set_caption("Pac-Man 42")
        self.clock = pygame.time.Clock()

        self.game_renderer = GameRenderer(self.screen)

        generator = MazeGenerator(
            size=(15, 15),
            perfect=False,
            seed=42,
        )
        generator.generate(seed=42)

        self.grid = Grid(15, 15, generator.maze)

        # Application state
        self.current_screen = "menu"
        self.player_name = ""
        self.final_score = 0
        self.message = ""

        # Highscore manager
        self.highscore_manager = HighscoreManager(
            self.config.highscore_filename
        )
        self.highscore_manager.load()

        # Fonts
        self.font = pygame.font.Font(None, 36)
        self.title_font = pygame.font.Font(None, 70)
        self.small_font = pygame.font.Font(None, 26)

        # Menu text surfaces
        self.title = self.title_font.render(
            "PAC-MAN 42", True, (166, 166, 70)
        )
        self.start_game_text = self.font.render(
            "START GAME", True, (212, 212, 184)
        )
        self.high_scores = self.font.render(
            "HIGH SCORES", True, (212, 212, 184)
        )
        self.instructions_text = self.font.render(
            "INSTRUCTIONS", True, (212, 212, 184)
        )
        self.quit_game = self.font.render(
            "QUIT", True, (212, 212, 184)
        )

        # Menu rectangles
        self.title_rect = self.title.get_rect(center=(400, 70))
        self.start_rect = self.start_game_text.get_rect(
            center=(400, 200)
        )
        self.scores_rect = self.high_scores.get_rect(
            center=(400, 280)
        )
        self.instructions_rect = self.instructions_text.get_rect(
            center=(400, 350)
        )
        self.quit_rect = self.quit_game.get_rect(
            center=(400, 430)
        )

        self.menu_screen = MenuScreen(self.screen)
        self.highscores_screen = HighscoresScreen(self.screen)
        self.instructions_screen = InstructionsScreen(self.screen)
        self.pause_screen = PauseScreen(self.screen)
        self.result_screen = ResultScreen(self.screen)
        self.name_input_screen = NameInputScreen(self.screen)

    def draw_game(self) -> None:
        snapshot = self.engine.get_snapshot()

        # Draw maze
        self.game_renderer.draw_maze(self.engine.grid)

        # Draw collectibles
        self.game_renderer.draw_pacgums(snapshot.pacgums)
        self.game_renderer.draw_supergums(snapshot.supergums)

        # Draw Pac-Man
        smooth_row, smooth_col = self.get_player_visual_position(
            snapshot
        )

        direction = self.get_player_facing_direction(snapshot)

        self.game_renderer.draw_pacman(
            smooth_row,
            smooth_col,
            direction,
        )

        # Draw ghosts
        ghost_interval = GHOST_INTERVAL

        if self.engine.edible_timer > 0:
            ghost_interval = GHOST_EDIBLE_INTERVAL

        self.game_renderer.draw_ghosts(
            snapshot.ghosts,
            self.engine.edible_timer,
            ghost_interval,
        )

        # Left panel: Ghost Radar
        self.game_renderer.draw_ghost_panel(
            snapshot.ghosts,
        )

        # Right panel: Power Panel
        self.game_renderer.draw_cheat_panel(
            invincible=self.engine.invincible,
            freeze=self.engine.freeze,
            speed=self.engine.speed,
            lives=snapshot.lives,
        )
        # Top HUD
        self.game_renderer.draw_hud(
            score=snapshot.score,
            lives=snapshot.lives,
            level=snapshot.level,
            time_left=int(self.engine.level_timer),
            status=snapshot.state.name,
        )

        # Bottom controls bar: P / ESC
        self.game_renderer.draw_controls_bar()

        # Pause overlay must be drawn last
        if self.is_paused:
            self.draw_pause()

    def draw_text(
        self,
        text: str,
        x: int,
        y: int,
        color: tuple[int, int, int] = (255, 255, 255),
    ) -> None:
        surface = self.font.render(text, True, color)
        self.screen.blit(surface, (x, y))

    def draw_background(self) -> None:
        background = self.backgrounds.get(self.current_screen)

        if background is not None:
            self.screen.blit(background, (0, 0))
        else:
            self.screen.fill((8, 12, 24))

    def draw_menu(self) -> None:
        self.menu_rects = self.menu_screen.draw(
            self.selected_option, self.game_renderer.pacman_sprite,
            self.game_renderer.ghost_sprites,
        )

    def draw_highscores(self) -> None:
        self.highscores_screen.draw(
            self.highscore_manager, self.podium_icons,
        )

    def draw_name_input(self) -> None:
        (
            self.name_cursor_visible,
            self.name_cursor_last_toggle,
            self.name_input_button_rect,
        ) = self.name_input_screen.draw(
            self.final_score, self.player_name, self.message,
            self.name_cursor_visible, self.name_cursor_last_toggle,
        )

    def start_game(self) -> None:
        self.engine = Engine(self.config)
        self.current_screen = "playing"
        self.is_paused = False
        self.player_name = ""
        self.message = ""

    def activate_menu_option(self, option: int) -> bool:
        if option == 0:
            self.start_game()

            # Reset Pac-Man and ghost movement animations
            self.game_renderer.reset_movement_animation()

            # Reset Pac-Man's facing direction
            self.facing_direction = Direction.EAST

        elif option == 1:
            self.current_screen = "highscores"

        elif option == 2:
            self.current_screen = "instructions"

        elif option == 3:
            return False

        return True

    def handle_name_input(self, event: pygame.event.Event) -> None:
        if event.key == pygame.K_ESCAPE:
            self.current_screen = "menu"

        elif event.key == pygame.K_BACKSPACE:
            self.player_name = self.player_name[:-1]
            self.message = ""

        elif event.key == pygame.K_RETURN:
            name = self.player_name.strip()

            if not name:
                self.message = "Please enter a valid name"
                return

            try:
                self.highscore_manager.add(name, self.final_score)
                self.highscore_manager.save()
            except ValueError as error:
                self.message = str(error)
                return

            self.current_screen = "menu"
            self.player_name = ""
            self.message = ""

        else:
            character = event.unicode

            if (
                len(self.player_name) < 10
                and len(character) == 1
                and (character.isascii() and character.isalnum()
                     or character == " ")
            ):
                self.player_name += character
                self.message = ""

    def draw_instructions(self) -> None:
        self.instructions_screen.draw(
            self.game_renderer.pacman_sprite, self.game_renderer.ghost_sprites,
        )

    def draw_pause(self) -> None:
        self.pause_screen.draw()

    def draw_game_over_or_won(self, won: bool) -> None:
        self.result_continue_button_rect = self.result_screen.draw(
            won, self.engine,
        )

    def get_player_visual_position(
        self, snapshot: GameSnapshot
    ) -> tuple[float, float]:
        previous_row, previous_col = snapshot.pacu_previous_position
        current_row, current_col = snapshot.pacu_position

        progress = snapshot.player_step_progress

        row_diff = current_row - previous_row
        col_diff = current_col - previous_col

        distance = abs(row_diff) + abs(col_diff)

        if distance != 1:
            return float(current_row), float(current_col)

        row = previous_row + row_diff * progress
        col = previous_col + col_diff * progress

        return row, col

    def get_player_facing_direction(
        self, snapshot: GameSnapshot
    ) -> Direction:
        previous_row, previous_col = snapshot.pacu_previous_position
        current_row, current_col = snapshot.pacu_position

        row_diff = current_row - previous_row
        col_diff = current_col - previous_col

        if (row_diff, col_diff) == (-1, 0):
            return Direction.NORTH

        elif (row_diff, col_diff) == (1, 0):
            return Direction.SOUTH

        elif (row_diff, col_diff) == (0, -1):
            return Direction.WEST

        elif (row_diff, col_diff) == (0, 1):
            return Direction.EAST

        return self.facing_direction

    def activate_cheat(self, key: int) -> None:

        if self.engine.state != GameState.PLAYING:
            return
        if self.current_screen != "playing":
            return

        if self.is_paused:
            return

        if key == 1:
            self.engine.toggle_invincible()

        elif key == 2:
            self.engine.toggle_freeze()

        elif key == 3:
            self.engine.toggle_speed()

        elif key == 4:
            self.engine.skip_level()

        elif key == 5:
            self.engine.add_extra_life()

        elif key == 6:
            self.engine.reset_cheats()

    def run(self) -> None:
        running = True

        while running:
            # 1. Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif self.current_screen == "menu":
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            running = False

                        elif event.key == pygame.K_DOWN:
                            self.selected_option = (
                                self.selected_option + 1
                            ) % 4

                        elif event.key == pygame.K_UP:
                            self.selected_option = (
                                self.selected_option - 1
                            ) % 4

                        elif event.key == pygame.K_RETURN:
                            running = self.activate_menu_option(
                                self.selected_option
                            )

                    elif event.type == pygame.MOUSEMOTION:
                        for index, rect in enumerate(
                            getattr(self, "menu_rects", [])
                        ):
                            if rect.collidepoint(event.pos):
                                self.selected_option = index
                                break

                    elif (
                        event.type == pygame.MOUSEBUTTONDOWN
                        and event.button == 1
                    ):
                        for index, rect in enumerate(
                            getattr(self, "menu_rects", [])
                        ):
                            if rect.collidepoint(event.pos):
                                self.selected_option = index
                                running = self.activate_menu_option(index)
                                break

                elif self.current_screen == "highscores":
                    if (
                        event.type == pygame.KEYDOWN
                        and event.key == pygame.K_ESCAPE
                    ):
                        self.current_screen = "menu"

                elif self.current_screen == "new_player":
                    if event.type == pygame.KEYDOWN:
                        self.handle_name_input(event)

                    elif (
                        event.type == pygame.MOUSEBUTTONDOWN
                        and event.button == 1
                    ):
                        button = getattr(
                            self, "name_input_button_rect", None
                        )

                        if button and button.collidepoint(event.pos):
                            enter_event = pygame.event.Event(
                                pygame.KEYDOWN,
                                {"key": pygame.K_RETURN, "unicode": "\r"},
                            )
                            self.handle_name_input(enter_event)

                elif self.current_screen == "instructions":
                    if (
                        event.type == pygame.KEYDOWN
                        and event.key == pygame.K_ESCAPE
                    ):
                        self.current_screen = "menu"

                elif self.current_screen == "playing":
                    # Keyboard controls
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            self.current_screen = "menu"
                            self.is_paused = False

                        elif event.key == pygame.K_p:
                            self.is_paused = not self.is_paused

                            if self.is_paused:
                                self.engine.pause_game()
                            else:
                                self.engine.resume_game()
                        elif not self.is_paused:
                            if event.key in (pygame.K_UP, pygame.K_w):
                                self.facing_direction = Direction.NORTH
                                self.engine.set_direction(Direction.NORTH)

                            elif event.key in (pygame.K_DOWN, pygame.K_s):
                                self.facing_direction = Direction.SOUTH
                                self.engine.set_direction(Direction.SOUTH)

                            elif event.key in (pygame.K_LEFT, pygame.K_a):
                                self.facing_direction = Direction.WEST
                                self.engine.set_direction(Direction.WEST)

                            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                                self.facing_direction = Direction.EAST
                                self.engine.set_direction(Direction.EAST)

                            elif event.key in (
                                pygame.K_1,
                                pygame.K_2,
                                pygame.K_3,
                                pygame.K_4,
                                pygame.K_5,
                                pygame.K_6,
                            ):
                                self.activate_cheat(event.key - pygame.K_0)

                    # NEW: Mouse cheat controls
                    elif (
                        event.type == pygame.MOUSEBUTTONDOWN
                        and event.button == 1
                        and not self.is_paused
                    ):
                        key = self.game_renderer.get_clicked_cheat(
                            event.pos
                        )

                        if key is not None:
                            self.activate_cheat(key)

                elif self.current_screen in ("game_over", "game_won"):
                    continue_requested = False

                    if (
                        event.type == pygame.KEYDOWN
                        and event.key == pygame.K_RETURN
                    ):
                        continue_requested = True

                    elif (
                        event.type == pygame.MOUSEBUTTONDOWN
                        and event.button == 1
                    ):
                        button = getattr(
                            self, "result_continue_button_rect", None
                        )

                        if button and button.collidepoint(event.pos):
                            continue_requested = True

                    if continue_requested:
                        self.final_score = self.engine.score
                        self.player_name = ""
                        self.message = ""
                        self.current_screen = "new_player"

            # 2. Stop immediately if user exits
            if not running:
                break

            # 3. Update game timing
            dt = self.clock.tick(60) / 1000.0

            # 4. Update engine
            if self.current_screen == "playing" and not self.is_paused:
                self.engine.dt_update(dt)

                if self.engine.state == GameState.GAME_OVER:
                    self.current_screen = "game_over"

                elif self.engine.state == GameState.LEVEL_WON:
                    self.engine.continue_game()

                    # Reset animation for the new level
                    self.game_renderer.reset_movement_animation()

                elif self.engine.state == GameState.GAME_WON:
                    self.current_screen = "game_won"

            # 5. Draw background
            self.draw_background()

            # 6. Draw active screen
            if self.current_screen == "menu":
                self.draw_menu()

            elif self.current_screen == "highscores":
                self.draw_highscores()

            elif self.current_screen == "new_player":
                self.draw_name_input()

            elif self.current_screen == "instructions":
                self.draw_instructions()

            elif self.current_screen == "playing":
                self.draw_game()

            elif self.current_screen == "game_over":
                self.draw_game_over_or_won(False)

            elif self.current_screen == "game_won":
                self.draw_game_over_or_won(True)

            # 7. Update display
            pygame.display.update()

        pygame.quit()


if __name__ == "__main__":
    try:
        renderer = Renderer()
        renderer.run()

    except KeyboardInterrupt:
        print("\nProgram interrupted by user (Ctrl+C).")

    finally:
        pygame.quit()
