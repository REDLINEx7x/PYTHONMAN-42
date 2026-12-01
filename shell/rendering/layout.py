import pygame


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

