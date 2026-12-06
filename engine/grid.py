from engine.models import Cell, Direction
from engine.errors import GridError


class Grid:
    """Store a copied wall grid and enforce legal corridor movement."""

    def __init__(
        self, width: int, height: int, cells: list[list[int]]
    ) -> None:
        """
        Validate dimensions, masks, and wall symmetry before copying cells.
        """
        if width <= 0 or height <= 0:
            raise GridError("width and height must be positive")

        if len(cells) != height:
            raise GridError("number of rows must equal height")

        for row in cells:
            if len(row) != width:
                raise GridError("every row must have width cells")
            if any(not 0 <= value <= 15 for value in row):
                raise GridError("wall values must be between 0 and 15")

        for r in range(height):
            for c in range(width - 1):
                east_wall = bool(cells[r][c] & Direction.EAST)
                west_wall = bool(cells[r][c + 1] & Direction.WEST)
                if east_wall != west_wall:
                    raise GridError(f"asymmetric wall at row {r}, col {c}")

        for c in range(width):
            for r in range(height - 1):
                north_wall = bool(cells[r + 1][c] & Direction.NORTH)
                south_wall = bool(cells[r][c] & Direction.SOUTH)
                if north_wall != south_wall:
                    raise GridError(f"asymmetric wall at row {r}, col {c}")

        self._height = height
        self._width = width
        self._cells = [row[:] for row in cells]

    def get_height(self) -> int:
        """Return the number of grid rows."""
        return self._height

    def get_width(self) -> int:
        """Return the number of grid columns."""
        return self._width

    def in_bounds(self, cell: Cell) -> bool:
        """Return whether the cell lies within the grid."""
        return (
            0 <= cell.row < self._height
            and 0 <= cell.col < self._width
        )

    def neighbor(self, cell: Cell, direction: Direction) -> Cell:
        """Return the adjacent coordinate without checking walls or bounds."""
        return Cell(
            cell.row + direction.row_step,
            cell.col + direction.col_step,
        )

    def can_move(self, cell: Cell, direction: Direction) -> bool:
        """Return whether a step stays in bounds and crosses no wall."""
        if not self.in_bounds(cell):
            return False
        neighbor = self.neighbor(cell, direction)
        if not self.in_bounds(neighbor):
            return False
        return not (self._cells[cell.row][cell.col] & direction)

    def open_neighbors(
        self, cell: Cell
    ) -> list[tuple[Direction, Cell]]:
        """List legal adjacent cells together with their directions."""
        moves: list[tuple[Direction, Cell]] = []
        for direction in Direction:
            if self.can_move(cell, direction):
                neighbor = self.neighbor(cell, direction)
                moves.append((direction, neighbor))
        return moves

    def walls_here(self, cell: Cell) -> int:
        """Return the cell wall mask or raise GridError outside the grid."""
        if not self.in_bounds(cell):
            raise GridError(
                f"Cell {cell} is outside grid bounds "
                f"(height={self._height}, width={self._width})."
            )
        return self._cells[cell.row][cell.col]

    def get_corners(self) -> list[Cell]:
        """Return top-left, top-right, bottom-left, and bottom-right cells."""
        top_left = Cell(0, 0)
        top_right = Cell(0, self._width - 1)
        bottom_left = Cell(self._height - 1, 0)
        bottom_right = Cell(self._height - 1, self._width - 1)
        return [top_left, top_right, bottom_left, bottom_right]

    def get_center(self) -> Cell:
        """Return the center cell using integer division for each axis."""
        center_row = self._height // 2
        center_col = self._width // 2
        return Cell(center_row, center_col)

    def get_all_cells(self) -> list[Cell]:
        """Return all cells in the grid in row-major order."""
        all_cells: list[Cell] = []
        for row in range(self._height):
            for col in range(self._width):
                all_cells.append(Cell(row, col))
        return all_cells
