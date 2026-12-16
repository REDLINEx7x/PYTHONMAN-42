import pygame
from shell.highscores import HighscoreManager
from shell.config import Config
from shell.rendering.game_renderer import GameRenderer
from shell.resources import resource_path
from engine.gameengine import Engine
from engine.models import Direction, GameState
from pathlib import Path
from engine.snapshot import GameSnapshot

from .screens.menu_screen import MenuScreen
from .screens.highscores_screen import HighscoresScreen
from .screens.instructions_screen import InstructionsScreen
from .screens.pause_screen import PauseScreen
from .screens.result_screen import ResultScreen
from .screens.name_input_screen import NameInputScreen


class Renderer:
    """Coordinate Pygame events, engine updates, screens, and score entry."""

    def __init__(self, config: Config) -> None:
        # Initialize pygame
        """
        Initialize the display, assets, screens, clock, and stored
        highscores.
        """
        pygame.init()
        self.is_paused = False
        self.selected_option = 0
        self.name_cursor_visible = True
        self.name_cursor_last_toggle = pygame.time.get_ticks()
        self.name_input_button_rect: pygame.Rect | None = None
        self.result_continue_button_rect: pygame.Rect | None = None
        self.menu_container_rect: pygame.Rect | None = None
        self.facing_direction = Direction.EAST
        # Configuration
        self.config = config
        self.podium_icons = [
            pygame.image.load(resource_path("assets/medals/crown.png")),
            pygame.image.load(resource_path("assets/medals/silver.png")),
            pygame.image.load(resource_path("assets/medals/bronze.png")),
        ]

        self.screen = pygame.display.set_mode(
                (0, 0),
                pygame.FULLSCREEN,
                )
        background_dir = Path(resource_path("assets/backgrounds"))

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
        pygame.display.set_caption("Pac-Man 42")
        self.clock = pygame.time.Clock()

        self.game_renderer = GameRenderer(self.screen)

        # Application state
        self.engine: Engine | None = None
        self.current_screen = "menu"
        self.player_name = ""
        self.final_score = 0
        self.message = ""

        # Highscore manager
        self.highscore_manager = HighscoreManager(
            self.config.highscore_filename
        )
        self.highscore_manager.load()

        # Lay out the three menu views in shared design coordinates.
        self.menu_canvas = pygame.Surface((950, 1000), pygame.SRCALPHA)
        self.menu_screen = MenuScreen(self.menu_canvas)
        self.highscores_screen = HighscoresScreen(self.menu_canvas)
        self.instructions_screen = InstructionsScreen(self.menu_canvas)
        self.pause_screen = PauseScreen(self.screen)
        self.result_screen = ResultScreen(self.screen)
        self.name_input_screen = NameInputScreen(self.screen)

    def draw_game(self) -> None:
        """Draw the maze, actors, panels, HUD, and optional pause overlay."""
        if self.engine is None:
            return
        snapshot = self.engine.get_snapshot()

        # Draw maze
        self.game_renderer.draw_maze(self.engine.grid)

        # Draw collectibles
        self.game_renderer.draw_pacgums(snapshot.pacgums)
        self.game_renderer.draw_supergums(snapshot.supergums)

        # Draw Pac-Man
        smooth_row, smooth_col = (
            self.game_renderer.get_player_visual_position(snapshot)
        )

        direction = self.get_player_facing_direction(snapshot)

        self.game_renderer.draw_pacman(
            smooth_row,
            smooth_col,
            direction,
        )

        # Draw ghosts
        self.game_renderer.draw_ghosts(snapshot)

        # Left panel: Ghost Radar
        self.game_renderer.draw_ghost_panel(
            snapshot.ghosts,
        )

        # Right panel: Power Panel
        self.game_renderer.draw_cheat_panel(
            invincible=snapshot.invincible,
            freeze=snapshot.freeze,
            speed=snapshot.speed,
            lives=snapshot.lives,
        )
        # Top HUD
        self.game_renderer.draw_hud(
            score=snapshot.score,
            lives=snapshot.lives,
            level=snapshot.level,
            time_left=int(snapshot.level_timeout),
            status=snapshot.state.name,
        )

        # Bottom controls bar: P / ESC
        self.game_renderer.draw_controls_bar()

        # Pause overlay must be drawn last
        if self.is_paused:
            self.draw_pause()

    def draw_background(self) -> None:
        """Draw the active screen background or a solid fallback color."""
        background = self.backgrounds.get(self.current_screen)

        if background is not None:
            self.screen.blit(background, (0, 0))
        else:
            self.screen.fill((8, 12, 24))

    def _present_menu(self) -> pygame.Rect:
        """Fit the foreground uniformly over the full-screen background."""
        bounds = self.menu_canvas.get_rect().fit(self.screen.get_rect())
        foreground = pygame.transform.smoothscale(
            self.menu_canvas, bounds.size
        )
        self.screen.blit(foreground, bounds)
        return bounds

    def draw_menu(self) -> None:
        """Draw menu choices and retain their mouse hit rectangles."""
        self.menu_canvas.fill((0, 0, 0, 0))
        buttons, container = self.menu_screen.draw(
            self.selected_option, self.game_renderer.pacman_sprite,
            self.game_renderer.ghost_sprites,
            self.game_renderer.assets.main_menu_image,
        )

        bounds = self._present_menu()
        width, height = self.menu_canvas.get_size()

        def to_display(rect: pygame.Rect) -> pygame.Rect:
            """Map both edges so adjacent pixel boundaries stay aligned."""
            left = round(rect.left * bounds.width / width)
            top = round(rect.top * bounds.height / height)
            right = round(rect.right * bounds.width / width)
            bottom = round(rect.bottom * bounds.height / height)
            return pygame.Rect(
                bounds.x + left, bounds.y + top, right - left, bottom - top
            )

        self.menu_rects = [to_display(button) for button in buttons]
        self.menu_container_rect = to_display(container)

    def draw_highscores(self) -> None:
        """Draw the stored leaderboard with its podium icons."""
        self.menu_canvas.fill((0, 0, 0, 0))
        self.highscores_screen.draw(
            self.highscore_manager, self.podium_icons,
        )
        self._present_menu()

    def draw_name_input(self) -> None:
        """Draw score entry and retain cursor timing and button geometry."""
        (
            self.name_cursor_visible,
            self.name_cursor_last_toggle,
            self.name_input_button_rect,
        ) = self.name_input_screen.draw(
            self.final_score, self.player_name, self.message,
            self.name_cursor_visible, self.name_cursor_last_toggle,
        )

    def start_game(self) -> None:
        """Create a fresh engine and clear pause, name, and death UI state."""
        self.engine = Engine(self.config)
        self.game_renderer.reset_death_animation()
        self.current_screen = "playing"
        self.is_paused = False
        self.player_name = ""
        self.message = ""

    def activate_menu_option(self, option: int) -> bool:
        """Activate a menu choice and return False when Quit is selected."""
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
        """Handle name editing, validation, submission, or return to menu."""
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
        """Draw controls and game rules using the loaded actor sprites."""
        self.menu_canvas.fill((0, 0, 0, 0))
        self.instructions_screen.draw(
            self.game_renderer.pacman_sprite, self.game_renderer.ghost_sprites,
        )
        self._present_menu()

    def draw_pause(self) -> None:
        """Draw the pause overlay above the current game view."""
        self.pause_screen.draw()

    def draw_game_over_or_won(self, won: bool) -> None:
        """
        Draw the result and retain its Continue button when a game exists.
        """
        if self.engine is None:
            return
        self.result_continue_button_rect = self.result_screen.draw(
            won, self.engine,
        )

    def get_player_facing_direction(
        self, snapshot: GameSnapshot
    ) -> Direction:
        """
        Infer heading from the last cell step, falling back to input
        heading.
        """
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
        """Apply a numbered cheat only during active, unpaused gameplay."""
        if self.engine is None:
            return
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

    def update_game(self, dt: float) -> None:
        """Advance play or death animation, then handle completion states."""
        if self.engine is None:
            return

        if self.game_renderer.is_death_animation_active():
            self.game_renderer.update_death_animation()

            if not self.game_renderer.is_death_animation_finished():
                return

            self.game_renderer.reset_death_animation()
            self.game_renderer.reset_movement_animation()
        else:
            previous_snapshot = self.engine.get_snapshot()
            self.engine.dt_update(dt)
            current_snapshot = self.engine.get_snapshot()

            if current_snapshot.lives < previous_snapshot.lives:
                death_snapshot = self.engine.death_snapshot
                if death_snapshot is None:
                    death_snapshot = previous_snapshot

                direction = self.get_player_facing_direction(
                    death_snapshot
                )
                self.game_renderer.start_death_animation(
                    previous_snapshot,
                    death_snapshot,
                    direction,
                )
                return

        if self.engine.state == GameState.GAME_OVER:
            self.current_screen = "game_over"
        elif self.engine.state == GameState.LEVEL_WON:
            self.engine.continue_game()
            self.game_renderer.reset_movement_animation()
        elif self.engine.state == GameState.GAME_WON:
            self.current_screen = "game_won"

    def run(self) -> None:
        """
        Process events, update gameplay, and render frames until exit is
        requested.
        """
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
                        hovered = False
                        for index, rect in enumerate(
                            getattr(self, "menu_rects", [])
                        ):
                            if rect.collidepoint(event.pos):
                                self.selected_option = index
                                hovered = True
                                break
                        if not hovered:
                            container = getattr(
                                self, "menu_container_rect", None
                            )
                            if (
                                container is None
                                or not container.collidepoint(event.pos)
                            ):
                                self.selected_option = 0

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
                    if self.game_renderer.is_death_animation_active():
                        if (
                            event.type == pygame.KEYDOWN
                            and event.key == pygame.K_ESCAPE
                        ):
                            self.game_renderer.reset_death_animation()
                            self.current_screen = "menu"
                            self.is_paused = False
                        continue

                    # Keyboard controls
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            self.current_screen = "menu"
                            self.is_paused = False

                        elif event.key == pygame.K_p:
                            self.is_paused = not self.is_paused

                            assert self.engine is not None
                            if self.is_paused:
                                self.engine.pause_game()
                            else:
                                self.engine.resume_game()
                        elif not self.is_paused:
                            assert self.engine is not None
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
                        if self.engine is not None:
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
                self.update_game(dt)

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
