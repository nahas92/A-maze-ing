"""Maze exporter module."""
from maze.maze import Maze


class MazeExporter:
    """Convert a Maze object into the required output file format."""

    def __init__(
        self,
        maze: Maze,
        output_file: str,
        entry: tuple[int, int],
        exit_: tuple[int, int],
        path: str | None,
    ) -> None:
        """Initialize exporter."""
        self._maze = maze
        self._output_file = output_file
        self._entry = entry
        self._exit = exit_
        self._path = path or ""

    def export(self) -> None:
        """Write maze to output file."""
        lines: list[str] = []

        for row in self._maze.grid:
            lines.append("".join(cell.to_hex() for cell in row))

        lines.append("")
        lines.append(f"{self._entry[0]},{self._entry[1]}")
        lines.append(f"{self._exit[0]},{self._exit[1]}")
        lines.append(self._path)

        try:
            with open(self._output_file, "w", encoding="utf-8") as f:
                for line in lines:
                    f.write(line + "\n")
        except Exception as e:
            raise RuntimeError(f"Export failed: {e}")
