"""Maze solver module."""
from collections import deque
from maze.maze import Maze
from maze.cell import Cell


class MazeSolver:
    """Find shortest path inside a maze."""

    def __init__(
        self,
        maze: Maze,
        start: tuple[int, int],
        end: tuple[int, int],
    ) -> None:
        """Initialize solver."""
        self._maze = maze
        self._start = start
        self._end = end

    def solve(self) -> tuple[list[tuple[int, int]], str]:
        """Run BFS and return (path_coords, direction_string)."""
        queue: deque[tuple[int, int]] = deque([self._start])
        visited: set[tuple[int, int]] = {self._start}
        parent: dict[tuple[int, int], tuple[int, int]] = {}

        while queue:
            x, y = queue.popleft()
            if (x, y) == self._end:
                break
            cell = self._maze.grid[y][x]
            moves = [
                ("N", x, y - 1),
                ("S", x, y + 1),
                ("W", x - 1, y),
                ("E", x + 1, y),
            ]
            for direction, nx, ny in moves:
                if not (
                    0 <= nx < self._maze.width
                    and 0 <= ny < self._maze.height
                ):
                    continue
                if (nx, ny) in visited:
                    continue
                if self._wall_blocks(cell, direction):
                    continue
                visited.add((nx, ny))
                parent[(nx, ny)] = (x, y)
                queue.append((nx, ny))

        coords = self._reconstruct(parent)
        return coords, self._to_directions(coords)

    def _wall_blocks(self, cell: Cell, direction: str) -> bool:
        """Return True if there is a wall in the given direction."""
        if direction == "N":
            return cell.north
        if direction == "S":
            return cell.south
        if direction == "W":
            return cell.west
        if direction == "E":
            return cell.east
        return True

    def _reconstruct(
        self,
        parent: dict[tuple[int, int], tuple[int, int]],
    ) -> list[tuple[int, int]]:
        """Reconstruct path from end back to start."""
        path = []
        node = self._end
        while node in parent:
            path.append(node)
            node = parent[node]
        path.append(self._start)
        path.reverse()
        return path

    def _to_directions(self, path: list[tuple[int, int]]) -> str:
        """Convert coordinate path to N/E/S/W string."""
        directions = []
        for i in range(1, len(path)):
            x1, y1 = path[i - 1]
            x2, y2 = path[i]
            if x2 == x1 + 1:
                directions.append("E")
            elif x2 == x1 - 1:
                directions.append("W")
            elif y2 == y1 + 1:
                directions.append("S")
            elif y2 == y1 - 1:
                directions.append("N")
        return "".join(directions)
