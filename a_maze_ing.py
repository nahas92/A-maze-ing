"""Main entry point for A-Maze-Ing project."""
import sys
from config_parser import parse_config
from maze.maze import Maze
from maze.generator import MazeGenerator
from maze.solver import MazeSolver
from maze.exporter import MazeExporter


def build_maze(
    config: dict,
) -> tuple[Maze, list[tuple[int, int]], str]:
    """Build maze from config and return maze, path coords, path dirs."""
    maze = Maze(config["WIDTH"], config["HEIGHT"])
    generator = MazeGenerator(
        maze,
        config.get("SEED", None),
        config.get("PERFECT", True),
    )
    generator.generate()
    solver = MazeSolver(maze, config["ENTRY"], config["EXIT"])
    coords, dirs = solver.solve()
    return maze, coords, dirs


def main() -> None:
    """Run full maze pipeline."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt")
        sys.exit(1)

    config_path = sys.argv[1]

    try:
        config = parse_config(config_path)
    except Exception as e:
        print(f"Config error: {e}")
        sys.exit(1)

    try:
        maze, coords, dirs = build_maze(config)
    except Exception as e:
        print(f"Maze generation error: {e}")
        sys.exit(1)

    exporter = MazeExporter(
        maze=maze,
        output_file=config["OUTPUT_FILE"],
        entry=config["ENTRY"],
        exit_=config["EXIT"],
        path=dirs,
    )
    try:
        exporter.export()
        print(f"Maze exported to: {config['OUTPUT_FILE']}")
    except Exception as e:
        print(f"Export error: {e}")
        sys.exit(1)

    def regenerate() -> tuple[Maze, list[tuple[int, int]]]:
        """Regenerate maze with incremented seed."""
        if config.get("SEED") is not None:
            config["SEED"] += 1
        new_maze, new_coords, new_dirs = build_maze(config)
        MazeExporter(
            maze=new_maze,
            output_file=config["OUTPUT_FILE"],
            entry=config["ENTRY"],
            exit_=config["EXIT"],
            path=new_dirs,
        ).export()
        return new_maze, new_coords

    maze.interactive_display(
        path=coords,
        entry=config["ENTRY"],
        exit_=config["EXIT"],
        regenerate_callback=regenerate,
    )


if __name__ == "__main__":
    main()
