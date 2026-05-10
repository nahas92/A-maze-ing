"""Maze structure module."""
from typing import Callable
from maze.cell import Cell

COLORS = {
    "default": "\033[0m",
    "red":     "\033[31m",
    "green":   "\033[32m",
    "yellow":  "\033[33m",
    "blue":    "\033[34m",
    "cyan":    "\033[36m",
    "white":   "\033[37m",
}
COLOR_NAMES = list(COLORS.keys())


class Maze:
    """Represent the maze grid."""

    def __init__(self, width: int, height: int) -> None:
        """Initialize an empty maze grid."""
        self._width = width
        self._height = height
        self._grid: list[list[Cell]] = []
        self._build_grid()

    @property
    def width(self) -> int:
        """Return maze width."""
        return self._width

    @property
    def height(self) -> int:
        """Return maze height."""
        return self._height

    @property
    def grid(self) -> list[list[Cell]]:
        """Return maze grid."""
        return self._grid

    def _build_grid(self) -> None:
        """Create a 2D grid of Cell objects."""
        self._grid = []
        for y in range(self._height):
            row: list[Cell] = []
            for x in range(self._width):
                row.append(Cell())
            self._grid.append(row)

    def display(
        self,
        path: list[tuple[int, int]] | None = None,
        show_path: bool = True,
        wall_color: str = "default",
    ) -> None:
        """Print ASCII representation of maze."""
        path_set: set[tuple[int, int]] = (
            set(path) if path and show_path else set()
        )
        wc = COLORS.get(wall_color, COLORS["default"])
        rs = COLORS["default"]

        for y in range(self._height):
            top_line = ""
            mid_line = ""
            for x in range(self._width):
                cell = self._grid[y][x]
                top_line += wc + ("+--" if cell.north else "+  ") + rs
                if x == 0:
                    mid_line += wc + ("|" if cell.west else " ") + rs
                if (x, y) in path_set:
                    mid_line += "\033[33m\xb7\033[0m "
                elif cell.is_42:
                    mid_line += "\033[36m  \033[0m"
                else:
                    mid_line += "  "
                mid_line += wc + ("|" if cell.east else " ") + rs
            print(top_line + wc + "+" + rs)
            print(mid_line)
        print(wc + "+" + ("--+") * self._width + rs)

    def interactive_display(
        self,
        path: list[tuple[int, int]] | None,
        entry: tuple[int, int],
        exit_: tuple[int, int],
        regenerate_callback: Callable[
            [], tuple["Maze", list[tuple[int, int]]]
        ],
    ) -> None:
        """Interactive terminal loop."""
        show_path = False
        color_idx = 0

        while True:
            print("\033[2J\033[H", end="")
            status = (
                f"Entry: {entry}  Exit: {exit_}"
                f"  |  Color: {COLOR_NAMES[color_idx]}"
                f"  |  Path: {'on' if show_path else 'off'}"
            )
            print(status)
            print(
                "[r] regenerate  [p] toggle path"
                "  [c] change color  [q] quit\n"
            )
            self.display(path, show_path, COLOR_NAMES[color_idx])

            try:
                cmd = input("\n> ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                print("\nGoodbye!")
                break

            if cmd == "q":
                print("Goodbye!")
                break
            elif cmd == "p":
                show_path = not show_path
            elif cmd == "c":
                color_idx = (color_idx + 1) % len(COLOR_NAMES)
            elif cmd == "r":
                new_maze, new_path = regenerate_callback()
                self._grid = new_maze._grid
                self._width = new_maze._width
                self._height = new_maze._height
                path = new_path
