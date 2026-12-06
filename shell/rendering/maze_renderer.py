import pygame
from .layout import GameLayout
from engine.grid import Grid
from engine.models import Cell, Direction


class MazeRenderer:
    """Lay out the maze and draw its walls and collectibles."""

    def __init__(
        self,
        screen: pygame.Surface,
        layout: GameLayout,
    ) -> None:
        """
        Store the surface and layout and initialize wall colors and
        thickness.
        """
        self.screen = screen
        self.layout = layout
        self.wall_color = (35, 75, 220)
        self.wall_highlight = (100, 160, 255)
        self.wall_thickness = 5

    def draw_maze(self, grid: Grid) -> None:
        """
        Update shared cell geometry and draw every wall in the supplied
        grid.
        """
        screen_width, screen_height = self.screen.get_size()

        self.layout.grid_height = grid.get_height()
        self.layout.grid_width = grid.get_width()

        margin = 30
        gap = 12
        box_width = (
            screen_width - 2 * margin - 4 * gap
        ) // 5

        # Fixed maze area under LIVES, LEVEL, TIME
        self.layout.maze_box_x = margin + box_width + gap
        self.layout.maze_box_y = 125
        self.layout.maze_box_width = 3 * box_width + 2 * gap
        self.layout.maze_box_height = max(
            1, screen_height - self.layout.maze_box_y - 90
        )

        # Cells fill the entire fixed maze area
        self.layout.cell_width = (
            self.layout.maze_box_width / self.layout.grid_width
        )
        self.layout.cell_height = (
            self.layout.maze_box_height / self.layout.grid_height
        )

        self.layout.offset_x = self.layout.maze_box_x
        self.layout.offset_y = self.layout.maze_box_y

        self.layout.cell_size = max(
            1,
            int(min(self.layout.cell_width, self.layout.cell_height)),
        )

        thickness = max(
            1,
            min(
                self.wall_thickness,
                int(min(self.layout.cell_width, self.layout.cell_height) / 5),
            ),
        )
        highlight = max(1, thickness // 3)

        for row in range(self.layout.grid_height):
            for col in range(self.layout.grid_width):
                cell = Cell(row, col)
                walls = grid.walls_here(cell)

                x1 = self.layout.offset_x + round(
                    col * self.layout.cell_width
                )
                x2 = self.layout.offset_x + round(
                    (col + 1) * self.layout.cell_width
                )
                y1 = self.layout.offset_y + round(
                    row * self.layout.cell_height
                )
                y2 = self.layout.offset_y + round(
                    (row + 1) * self.layout.cell_height
                )

                width = x2 - x1
                height = y2 - y1

                if walls & Direction.NORTH:
                    pygame.draw.rect(
                        self.screen,
                        self.wall_color,
                        (x1, y1, width, thickness),
                    )
                    pygame.draw.rect(
                        self.screen,
                        self.wall_highlight,
                        (x1, y1, width, highlight),
                    )

                if walls & Direction.EAST:
                    pygame.draw.rect(
                        self.screen,
                        self.wall_color,
                        (x2 - thickness, y1, thickness, height),
                    )
                    pygame.draw.rect(
                        self.screen,
                        self.wall_highlight,
                        (x2 - highlight, y1, highlight, height),
                    )

                if walls & Direction.SOUTH:
                    pygame.draw.rect(
                        self.screen,
                        self.wall_color,
                        (x1, y2 - thickness, width, thickness),
                    )
                    pygame.draw.rect(
                        self.screen,
                        self.wall_highlight,
                        (x1, y2 - highlight, width, highlight),
                    )

                if walls & Direction.WEST:
                    pygame.draw.rect(
                        self.screen,
                        self.wall_color,
                        (x1, y1, thickness, height),
                    )
                    pygame.draw.rect(
                        self.screen,
                        self.wall_highlight,
                        (x1, y1, highlight, height),
                    )

    def draw_supergums(
        self,
        supergums: frozenset[tuple[int, int]],
    ) -> None:

        """
        Draw power pellets at their cell centers using the current layout.
        """
        for row, col in supergums:
            center_x = self.layout.offset_x + round(
                (col + 0.5) * self.layout.cell_width
            )
            center_y = self.layout.offset_y + round(
                (row + 0.5) * self.layout.cell_height
            )
            pygame.draw.circle(
                self.screen,
                (255, 255, 255),
                (center_x, center_y),
                7,
            )

    def draw_pacgums(
        self,
        pacgums: frozenset[tuple[int, int]],
    ) -> None:
        """
        Draw regular pellets at their cell centers using the current
        layout.
        """
        for row, col in pacgums:
            center_x = self.layout.offset_x + round(
                (col + 0.5) * self.layout.cell_width
            )
            center_y = self.layout.offset_y + round(
                (row + 0.5) * self.layout.cell_height
            )

            pygame.draw.circle(
                self.screen,
                (255, 255, 255),
                (center_x, center_y),
                3,
            )
