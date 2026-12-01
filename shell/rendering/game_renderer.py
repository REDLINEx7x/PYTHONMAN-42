import pygame
from engine.grid import Grid
from engine.models import Direction
from .layout import GameLayout
from .assets import Assets
from .animation import MovementAnimation
from .maze_renderer import MazeRenderer
from .creature_renderer import CreatureRenderer
from .hud_renderer import HUDRenderer
from .ghost_panel import GhostPanel
from .cheat_panel import CheatPanel


class GameRenderer:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.font = pygame.font.Font(None, 36)
        self.layout = GameLayout(screen)
        self.assets = Assets()
        self.animation = MovementAnimation()
        self.maze_renderer = MazeRenderer(screen, self.layout)
        self.creature_renderer = CreatureRenderer(
            screen, self.layout, self.assets, self.animation,
        )
        self.hud_renderer = HUDRenderer(screen, self.layout)
        self.ghost_panel = GhostPanel(screen, self.layout, self.assets)
        self.cheat_panel = CheatPanel(screen, self.layout)

    def draw_maze(self, grid: Grid) -> None:
        self.maze_renderer.draw_maze(grid)

    def draw_supergums(
        self,
        supergums: frozenset[tuple[int, int]],
    ) -> None:
        self.maze_renderer.draw_supergums(supergums)

    def draw_pacgums(
        self,
        pacgums: frozenset[tuple[int, int]],
    ) -> None:
        self.maze_renderer.draw_pacgums(pacgums)

    def draw_pacman(
        self,
        row: float,
        col: float,
        direction: Direction,
    ) -> None:
        self.creature_renderer.draw_pacman(row, col, direction)

    def draw_ghosts(
        self,
        ghosts,
        edible_timer: float,
        move_interval: float,
    ) -> None:
        self.creature_renderer.draw_ghosts(ghosts, edible_timer, move_interval)

    def draw_hud(
        self,
        score: int,
        lives: int,
        level: int,
        time_left: int,
        status: str = "PLAYING",
    ) -> None:
        self.hud_renderer.draw_hud(score, lives, level, time_left, status)

    def draw_controls_bar(self) -> None:
        self.hud_renderer.draw_controls_bar()

    def draw_ghost_panel(self, ghosts) -> None:
        self.ghost_panel.draw_ghost_panel(ghosts)

    def get_clicked_cheat(
        self,
        position: tuple[int, int],
    ) -> int | None:
        return self.cheat_panel.get_clicked_cheat(position)

    def draw_cheat_panel(
        self,
        invincible: bool,
        freeze: bool,
        speed: bool,
        lives: int,
    ) -> None:
        self.cheat_panel.draw_cheat_panel(invincible, freeze, speed, lives)

    def reset_movement_animation(self) -> None:
        self.animation.reset_movement_animation()

    def get_player_visual_position(
        self, snapshot
    ) -> tuple[float, float]:
        return self.animation.get_player_visual_position(snapshot)

    @property
    def pacman_sprite(self) -> pygame.Surface:
        return self.assets.pacman_sprite

    @property
    def ghost_sprites(self) -> list[pygame.Surface]:
        return self.assets.ghost_sprites
