"""Cell module for maze generation."""


class Cell:
    """Represent a single maze cell."""

    def __init__(self) -> None:
        """Initialize a cell with all walls closed."""
        self._north: bool = True
        self._east: bool = True
        self._south: bool = True
        self._west: bool = True
        self._visited: bool = False
        self._is_42: bool = False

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
        """Return whether cell is part of the 42 pattern."""
        return self._is_42

    def visit(self) -> None:
        """Mark the cell as visited."""
        self._visited = True

    def mark_42(self) -> None:
        """Mark this cell as part of the 42 pattern."""
        self._is_42 = True

    def remove_wall(self, direction: str) -> None:
        """Remove a wall in a given direction."""
        if direction == "N":
            self._north = False
        elif direction == "E":
            self._east = False
        elif direction == "S":
            self._south = False
        elif direction == "W":
            self._west = False
        else:
            raise ValueError("Invalid direction")

    def set_wall(self, direction: str) -> None:
        """Close a wall in a given direction."""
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
