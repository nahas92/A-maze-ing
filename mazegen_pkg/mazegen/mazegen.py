"""mazegen — reusable maze generator module."""
import random
import sys
from collections import deque


_P4 = [
    (0, 0), (2, 0),
    (0, 1), (2, 1),
    (0, 2), (1, 2), (2, 2),
    (2, 3),
    (2, 4),
]
_P2 = [
    (0, 0), (1, 0), (2, 0),
    (2, 1),
    (0, 2), (1, 2), (2, 2),
    (0, 3),
    (0, 4), (1, 4), (2, 4),
]
_OFFSETS_42 = _P4 + [(c + 4, r) for c, r in _P2]
_42W, _42H = 7, 5


class Cell:
    """A single maze cell with four walls."""

    def __init__(self) -> None:
        """Initialize cell with all walls closed."""
        self._north = True
        self._east = True
        self._south = True
        self._west = True
        self._visited = False
        self._is_42 = False

    @property
    def north(self) -> bool:
        """Return north wall state."""
        return self._north

    @property
    def east(self) -> bool:
        """Return east wall state."""
        return self._east

    @property
    def south(self) -> bool:
        """Return south wall state."""
        return self._south

    @property
    def west(self) -> bool:
        """Return west wall state."""
        return self._west

    @property
    def visited(self) -> bool:
        """Return visited state."""
        return self._visited

    @property
    def is_42(self) -> bool:
        """Return whether cell is part of 42 pattern."""
        return self._is_42

    def visit(self) -> None:
        """Mark cell as visited."""
        self._visited = True

    def mark_42(self) -> None:
        """Mark cell as part of 42 pattern."""
        self._is_42 = True

    def remove_wall(self, direction: str) -> None:
        """Remove a wall in given direction."""
        if direction == "N":
            self._north = False
        elif direction == "E":
            self._east = False
        elif direction == "S":
            self._south = False
        elif direction == "W":
            self._west = False

    def set_wall(self, direction: str) -> None:
        """Close a wall in given direction."""
        if direction == "N":
            self._north = True
        elif direction == "E":
            self._east = True
        elif direction == "S":
            self._south = True
        elif direction == "W":
            self._west = True

    def to_hex(self) -> str:
        """Return hex digit encoding which walls are closed."""
        value = 0
        if self._north:
            value |= 1
        if self._east:
            value |= 2
        if self._south:
            value |= 4
        if self._west:
            value |= 8
        return format(value, "X")


class Maze:
    """2D grid of Cell objects."""

    def __init__(self, width: int, height: int) -> None:
        """Initialize maze grid."""
        self._width = width
        self._height = height
        self._grid: list[list[Cell]] = [
            [Cell() for _ in range(width)] for _ in range(height)
        ]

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


class MazeGenerator:
    """
    Generate a maze with DFS backtracking.

    Parameters
    ----------
    width : int
    height : int
    seed : int | None
        Seed for reproducibility.
    perfect : bool
        True  = perfect maze (single path between any two cells).
        False = imperfect maze with extra loops.

    Example
    -------
    >>> gen = MazeGenerator(width=20, height=15, seed=42, perfect=True)
    >>> gen.generate()
    >>> coords, directions = gen.solve(start=(0, 0), end=(19, 14))
    >>> print(directions)
    """

    def __init__(
        self,
        width: int,
        height: int,
        seed: int | None = None,
        perfect: bool = True,
    ) -> None:
        """Initialize the generator."""
        if width <= 0 or height <= 0:
            raise ValueError("width and height must be positive")
        self._maze = Maze(width, height)
        self._perfect = perfect
        self._rng = random.Random(seed)

    @property
    def maze(self) -> Maze:
        """Return the Maze object."""
        return self._maze

    def generate(self) -> None:
        """Generate the maze in place."""
        self._place_42()
        self._dfs(0, 0)
        if not self._perfect:
            self._extra_passages()
        self._fix_3x3()

    def solve(
        self,
        start: tuple[int, int],
        end: tuple[int, int],
    ) -> tuple[list[tuple[int, int]], str]:
        """
        Find shortest path with BFS.

        Returns
        -------
        coords : list of (x, y) tuples from start to end
        directions : string of N/E/S/W moves
        """
        queue: deque[tuple[int, int]] = deque([start])
        visited: set[tuple[int, int]] = {start}
        parent: dict[tuple[int, int], tuple[int, int]] = {}

        while queue:
            x, y = queue.popleft()
            if (x, y) == end:
                return self._reconstruct(parent, start, end)
            cell = self._maze.grid[y][x]
            moves = [
                ("N", x, y - 1),
                ("S", x, y + 1),
                ("W", x - 1, y),
                ("E", x + 1, y),
            ]
            for d, nx, ny in moves:
                if not (
                    0 <= nx < self._maze.width
                    and 0 <= ny < self._maze.height
                ):
                    continue
                if (nx, ny) in visited:
                    continue
                wall_map = {
                    "N": cell.north,
                    "S": cell.south,
                    "E": cell.east,
                    "W": cell.west,
                }
                if wall_map[d]:
                    continue
                visited.add((nx, ny))
                parent[(nx, ny)] = (x, y)
                queue.append((nx, ny))

        return [], ""

    def _place_42(self) -> None:
        """Mark the 42 pattern cells."""
        w, h = self._maze.width, self._maze.height
        if w < _42W + 2 or h < _42H + 2:
            print(
                "Warning: maze too small to embed '42' pattern.",
                file=sys.stderr,
            )
            return
        ox = (w - _42W) // 2
        oy = (h - _42H) // 2
        for dc, dr in _OFFSETS_42:
            cell = self._maze.grid[oy + dr][ox + dc]
            cell.mark_42()
            cell.visit()

    def _dfs(self, sx: int, sy: int) -> None:
        """Iterative DFS to carve the maze."""
        stack = [(sx, sy)]
        self._maze.grid[sy][sx].visit()
        opposite = {"N": "S", "S": "N", "E": "W", "W": "E"}

        while stack:
            x, y = stack[-1]
            dirs = ["N", "E", "S", "W"]
            self._rng.shuffle(dirs)
            moved = False
            for d in dirs:
                nx, ny = self._nbr(x, y, d)
                if not self._ok(nx, ny):
                    continue
                nb = self._maze.grid[ny][nx]
                if nb.visited or nb.is_42:
                    continue
                self._maze.grid[y][x].remove_wall(d)
                nb.remove_wall(opposite[d])
                nb.visit()
                stack.append((nx, ny))
                moved = True
                break
            if not moved:
                stack.pop()

    def _extra_passages(self) -> None:
        """Add extra passages for non-perfect maze."""
        w, h = self._maze.width, self._maze.height
        candidates: list[tuple[int, int, str, int, int]] = []
        opposite = {"E": "W", "S": "N"}
        for y in range(h):
            for x in range(w):
                cell = self._maze.grid[y][x]
                if cell.is_42:
                    continue
                if x + 1 < w and cell.east:
                    if not self._maze.grid[y][x + 1].is_42:
                        candidates.append((x, y, "E", x + 1, y))
                if y + 1 < h and cell.south:
                    if not self._maze.grid[y + 1][x].is_42:
                        candidates.append((x, y, "S", x, y + 1))
        self._rng.shuffle(candidates)
        for x, y, d, nx, ny in candidates[:max(1, (w * h) // 8)]:
            self._maze.grid[y][x].remove_wall(d)
            self._maze.grid[ny][nx].remove_wall(opposite[d])

    def _fix_3x3(self) -> None:
        """Break any fully open 3x3 areas."""
        w, h = self._maze.width, self._maze.height
        for y in range(h - 2):
            for x in range(w - 2):
                if self._is_3x3_open(x, y):
                    self._maze.grid[y + 1][x + 1].set_wall("N")
                    self._maze.grid[y][x + 1].set_wall("S")

    def _is_3x3_open(self, ox: int, oy: int) -> bool:
        """Return True if 3x3 block at (ox,oy) is fully open."""
        for row in range(3):
            for col in range(2):
                if self._maze.grid[oy + row][ox + col].east:
                    return False
        for col in range(3):
            for row in range(2):
                if self._maze.grid[oy + row][ox + col].south:
                    return False
        return True

    def _nbr(self, x: int, y: int, d: str) -> tuple[int, int]:
        """Return neighbour coordinates in given direction."""
        if d == "N":
            return x, y - 1
        if d == "S":
            return x, y + 1
        if d == "W":
            return x - 1, y
        return x + 1, y

    def _ok(self, x: int, y: int) -> bool:
        """Check if (x, y) is inside maze bounds."""
        return 0 <= x < self._maze.width and 0 <= y < self._maze.height

    def _reconstruct(
        self,
        parent: dict[tuple[int, int], tuple[int, int]],
        start: tuple[int, int],
        end: tuple[int, int],
    ) -> tuple[list[tuple[int, int]], str]:
        """Reconstruct path and convert to directions."""
        path: list[tuple[int, int]] = []
        node = end
        while node in parent:
            path.append(node)
            node = parent[node]
        path.append(start)
        path.reverse()
        dirs = []
        for i in range(1, len(path)):
            x1, y1 = path[i - 1]
            x2, y2 = path[i]
            if x2 == x1 + 1:
                dirs.append("E")
            elif x2 == x1 - 1:
                dirs.append("W")
            elif y2 == y1 + 1:
                dirs.append("S")
            else:
                dirs.append("N")
        return path, "".join(dirs)


__all__ = ["MazeGenerator", "Maze", "Cell"]
