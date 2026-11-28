import pygame
from engine.grid import Grid


class GameLayout:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.offset_x = 0
        self.offset_y = 0
        self.cell_size = 25
        self.grid_height: int
        self.grid_width: int
        self.maze_box_x: int
        self.maze_box_y: int
        self.maze_box_width: int
        self.maze_box_height: int
        self.cell_width: float
        self.cell_height: float

    def calculate_cell_size(self, grid: Grid) -> int:
        screen_width, screen_height = self.screen.get_size()

        # Reserve space for the interface
        side_panel_width = 250
        top_hud_height = 110
        bottom_panel_height = 90
        margin = 30

        available_width = (
            screen_width - 2 * side_panel_width - 2 * margin
        )

        available_height = (
            screen_height - top_hud_height
            - bottom_panel_height - 2 * margin
        )

        cell_width = available_width // grid.get_width()
        cell_height = available_height // grid.get_height()

        return max(1, min(cell_width, cell_height))
