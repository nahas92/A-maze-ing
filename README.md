*This project has been created as part of the 42 curriculum by aalnahas, alsaleh.*

# A-Maze-Ing

## Description

A-Maze-Ing is a maze generator written in Python. It takes a configuration file as input, generates a random maze, and outputs it to a file using a hexadecimal wall representation. The maze can be perfect (single path between entry and exit) or imperfect (multiple paths). It also embeds a visible "42" pattern made of fully closed cells, and provides an interactive ASCII terminal display.

## Instructions

### Requirements

    pip install -r requirements.txt

### Run

    python3 a_maze_ing.py config.txt

Or using make:

    make run

### Config File Format

The config file must contain one KEY=VALUE pair per line. Lines starting with # are comments and are ignored.

| Key         | Description              | Example                      |
|-------------|--------------------------|------------------------------|
| WIDTH       | Maze width in cells      | WIDTH=20                     |
| HEIGHT      | Maze height in cells     | HEIGHT=15                    |
| ENTRY       | Entry coordinates x,y    | ENTRY=0,0                    |
| EXIT        | Exit coordinates x,y     | EXIT=19,14                   |
| OUTPUT_FILE | Output filename          | OUTPUT_FILE=maze_output.txt  |
| PERFECT     | Perfect maze? True/False | PERFECT=True                 |
| SEED        | Random seed (optional)   | SEED=42                      |

Example config.txt:

    # Maze size
    WIDTH=20
    HEIGHT=15
    ENTRY=0,0
    EXIT=19,14
    OUTPUT_FILE=maze_output.txt
    PERFECT=True
    SEED=42

### Interactive Controls

| Key | Action                  |
|-----|-------------------------|
| r   | Regenerate a new maze   |
| p   | Show / hide solution path |
| c   | Cycle wall colour       |
| q   | Quit                    |

### Install mazegen Package

    pip install mazegen-1.0.0-py3-none-any.whl

To rebuild from source:

    cd mazegen_pkg
    pip install build
    python3 -m build --wheel

## Maze Generation Algorithm

We used Depth-First Search (DFS) with iterative backtracking, also known as recursive backtracker.

### How it works

1. Start at cell (0,0) and mark it visited.
2. Pick a random unvisited neighbour, remove the wall between them, move there.
3. If no unvisited neighbours exist, backtrack to the previous cell.
4. Repeat until all cells are visited.

For non-perfect mazes, extra random passages are added after DFS to create loops.

### Why we chose it

- Simple to implement and understand.
- Produces long winding corridors which makes mazes challenging.
- Guarantees every cell is visited so no isolated cells.
- Easy to make reproducible with a seed.

## Reusable Code

The maze generator is packaged as a standalone pip-installable module called mazegen.

### Usage

    from mazegen import MazeGenerator

    gen = MazeGenerator(width=20, height=15, seed=42, perfect=True)
    gen.generate()

    grid = gen.maze.grid
    cell = grid[row][col]
    cell.north      # True = wall closed
    cell.to_hex()   # hex digit 0..F

    coords, directions = gen.solve(start=(0, 0), end=(19, 14))
    print(directions)

### Parameters

| Parameter | Type | Default | Description            |
|-----------|------|---------|------------------------|
| width     | int  | -       | Number of columns      |
| height    | int  | -       | Number of rows         |
| seed      | int  | None    | Reproducibility seed   |
| perfect   | bool | True    | Single path or loops   |

## Resources

- Maze generation algorithms: https://en.wikipedia.org/wiki/Maze_generation_algorithm
- Recursive backtracker: http://weblog.jamisbuck.org/2010/12/27/maze-generation-recursive-backtracker
- BFS pathfinding: https://en.wikipedia.org/wiki/Breadth-first_search
- Python packaging guide: https://packaging.python.org/en/latest/tutorials/packaging-projects/

### AI Usage

We used Claude (Anthropic) throughout this project for the following tasks:
- Fixing bugs in the maze generator, solver, and exporter
- Enforcing the no-3x3 open area constraint
- Implementing the 42 pixel pattern
- Fixing flake8 and mypy linting errors
- Structuring the pip package

## Team and Project Management

### Roles

- aalnahas: maze generation logic, DFS algorithm, 42 pattern, terminal display
- alsaleh: solver (BFS), exporter, config parser, pip package, README

### Planning

We started by building the core pipeline: config parsing, maze generation, solving, and export. Once the basics worked we added the 42 pattern, interactive display, linting fixes, and finally the pip package. The main thing that took longer than expected was getting the 42 pattern placed correctly and making the output format match the subject exactly.

### What worked well

- DFS with an explicit stack avoided Python recursion limit issues on large mazes.
- Separating the code into small focused modules made debugging easy.
- Using a seed made testing reproducible.

### What could be improved

- The ASCII display could be replaced with a graphical display using MLX.
- The 42 pattern visibility could be improved with better cell sizing.
- Could support multiple generation algorithms such as Prim's or Kruskal's.

### Tools used

- Python 3.12
- flake8 and mypy for linting and type checking
- Claude (Anthropic) for AI assistance
- VS Code as editor