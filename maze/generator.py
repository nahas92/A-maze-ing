"""Maze generator module."""
import random
import sys
from maze.maze import Maze

# "42" pixel pattern — each digit is 3 wide x 5 tall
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


class MazeGenerator:
    """Generate a maze using DFS backtracking algorithm."""

    def __init__(
        self,
        maze: Maze,
        seed: int | None = None,
        perfect: bool = True,
    ) -> None:
        """Initialize the generator."""
        self._maze = maze
        self._seed = seed
        self._perfect = perfect
        self._rng = random.Random(seed)

    def generate(self) -> Maze:
        """Generate the maze."""
        self._place_42()
        self._dfs(0, 0)
        if not self._perfect:
            self._add_extra_passages()
        self._fix_3x3()
        return self._maze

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

    def _dfs(self, x: int, y: int) -> None:
        """Iterative DFS to carve the maze."""
        stack = [(x, y)]
        self._maze.grid[y][x].visit()
        opposite = {"N": "S", "S": "N", "E": "W", "W": "E"}

        while stack:
            cx, cy = stack[-1]
            directions = ["N", "E", "S", "W"]
            self._rng.shuffle(directions)
            moved = False
            for direction in directions:
                nx, ny = self._neighbor(cx, cy, direction)
                if not self._is_valid(nx, ny):
                    continue
                neighbor = self._maze.grid[ny][nx]
                if neighbor.visited or neighbor.is_42:
                    continue
                self._maze.grid[cy][cx].remove_wall(direction)
                neighbor.remove_wall(opposite[direction])
                neighbor.visit()
                stack.append((nx, ny))
                moved = True
                break
            if not moved:
                stack.pop()

    def _add_extra_passages(self) -> None:
        """Add extra random passages for a non-perfect maze."""
        w, h = self._maze.width, self._maze.height
        candidates: list[tuple[int, int, str, int, int]] = []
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
        opposite = {"E": "W", "S": "N"}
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
        """Return True if the 3x3 block at (ox,oy) is fully open."""
        for row in range(3):
            for col in range(2):
                if self._maze.grid[oy + row][ox + col].east:
                    return False
        for col in range(3):
            for row in range(2):
                if self._maze.grid[oy + row][ox + col].south:
                    return False
        return True

    def _neighbor(self, x: int, y: int, direction: str) -> tuple[int, int]:
        """Return coordinates of the neighbour in a given direction."""
        if direction == "N":
            return x, y - 1
        if direction == "S":
            return x, y + 1
        if direction == "W":
            return x - 1, y
        return x + 1, y

    def _is_valid(self, x: int, y: int) -> bool:
        """Check if (x, y) is inside maze bounds."""
        return 0 <= x < self._maze.width and 0 <= y < self._maze.height
