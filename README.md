*This project has been created as part of the 42 curriculum by jurdiale, pabfajar.*

# A-Maze-ing

A-Maze-ing is a Python project developed as part of the 42 curriculum. It generates customizable mazes, displays them in the terminal and exports them to a text file.

The project implements two maze generation modes, a terminal interface and a reusable Python package called `mazegen`.

## Table of Contents

- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Configuration](#configuration)
- [Maze Generation](#maze-generation)
- [Terminal Interface](#terminal-interface)
- [Output Format](#output-format)
- [Reusable Package: mazegen](#reusable-package-mazegen)
- [Makefile](#makefile)
- [Project Structure](#project-structure)
- [Team](#team)
- [License](#license)
- [Resources and AI Usage](#resources-and-ai-usage)

## Features

- Generate mazes with configurable dimensions.
- Select between Perfect Maze and Pac-Man generation modes.
- Define custom entry and exit coordinates.
- Use random seeds to reproduce generated mazes.
- Automatically calculate the shortest path between entry and exit.
- Display mazes in the terminal using ANSI colors.
- Show or hide the shortest path.
- Change wall and 42 pattern colors.
- Export mazes using the hexadecimal format required by the project subject.
- Use the maze generation engine independently through the `mazegen` package.

## Requirements

The project requires:

- Python 3.10 or later.
- pip, the Python package installer.
- GNU Make.

The development tools used by the project are:

| Tool | Purpose |
|---|---|
| pip | Installs and manages Python packages. |
| flake8 | Checks Python code style and detects common errors. |
| mypy | Performs static type checking. |
| build | Builds distributable Python packages. |
| pytest | Runs automated tests. |

## Installation

Clone the repository:

```bash
git clone https://github.com/jurdiale/A-MAZE-ING.git
cd A-MAZE-ING
```

Install the required development tools:

```bash
make install
```

This command updates pip and installs flake8, mypy, build and pytest.

## Usage

The main application is launched from the project root directory.

To run the application using the default configuration file:

```bash
make run
```

Alternatively, run the main script directly:

```bash
python3 a_maze_ing.py config.txt
```

The application performs the following operations:

1. Reads and validates the configuration file.
2. Creates a maze generator using the specified parameters.
3. Generates the maze.
4. Calculates the shortest path from entry to exit.
5. Exports the maze to the configured output file.
6. Opens the interactive terminal menu.

To run the application with the Python debugger:

```bash
make debug
```

## Configuration

The application uses a text configuration file named `config.txt`.

Each configuration parameter is defined using the format:

```text
KEY=VALUE
```

### Example configuration

```ini
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=False
SEED=42
```

### Configuration parameters

| Parameter | Description | Required |
|---|---|---|
| `WIDTH` | Number of cells in each maze row. | Yes |
| `HEIGHT` | Number of cells in each maze column. | Yes |
| `ENTRY` | Starting cell coordinates, in `x,y` format. | Yes |
| `EXIT` | Destination cell coordinates, in `x,y` format. | Yes |
| `OUTPUT_FILE` | Name or path of the file where the maze is exported. | Yes |
| `PERFECT` | Selects the generation mode: `TRUE` or `FALSE`. | Yes |
| `SEED` | Integer used to initialize the random number generator. | No |

### Coordinates

Coordinates use the `(x, y)` convention:

- `x` represents the horizontal position, starting at the left.
- `y` represents the vertical position, starting at the top.
- The top-left cell is `(0,0)`.

The entry and exit must be different and must remain within the maze boundaries.

### Random seed

The `SEED` parameter is optional.

When a seed is provided, the random number generator is initialized with that value. Using the same configuration and seed produces the same maze.

If the seed is omitted, the application generates a random seed automatically.

When a new maze is requested through the terminal menu, a new random seed is used.

## Maze Generation

The generation engine is implemented in the `MazeGenerator` class, located in the `mazegen` package.

The generator uses a grid-based representation in which each cell stores information about its four walls.

The generation process includes:

1. Initializing the grid with all walls closed.
2. Placing the 42 pattern.
3. Carving passages between available cells.
4. Checking maze connectivity.
5. Applying the selected generation mode.
6. Calculating the shortest path between entry and exit.

### Perfect Maze

Set:

```ini
PERFECT=True
```

A perfect maze contains no loops.

There is exactly one possible route between any two connected, traversable cells.

The generation algorithm carves passages while avoiding cycles.

### Pac-Man Mode

Set:

```ini
PERFECT=False
```

Pac-Man Mode generates a maze with multiple independent routes.

It includes the required open positions in the four corners and the centre, and creates at least two independent loops.

The generator also attempts to minimize dead ends while maintaining connectivity and preserving the 42 pattern.

### The 42 Pattern

The generator places a visible 42 pattern made of fully closed cells.

These cells are excluded from normal maze carving, preserving the shape of the pattern.

If the maze dimensions are too small to accommodate the pattern, it is omitted.

## Terminal Interface

After generating and exporting the maze, the application displays an interactive menu.

The available options are:

| Option | Function |
|---|---|
| `1` | Generate a new maze. |
| `2` | Show or hide the shortest path. |
| `3` | Change the wall color. |
| `4` | Change the 42 pattern color. |
| `5` | Exit the application. |

### Generate a new maze

Generates another maze using the current configuration.

A new random seed is used, and the output file is updated.

### Show / hide the shortest path

Toggles the visualization of the shortest route from the entry to the exit.

The path is calculated by the generator and displayed without changing the maze structure.

### Change wall color

Cycles through the available wall colors.

### Change 42 pattern color

Cycles through the available colors used to display the 42 pattern.

### Exit

Closes the terminal interface.

The interface uses ANSI escape sequences to render colored walls, passages, the entry, the exit, the shortest path and the 42 pattern.

## Output Format

Each generated maze is exported to the file specified by `OUTPUT_FILE`.

The file contains the following sections:

1. The maze grid encoded in hexadecimal.
2. An empty line separating the grid from the remaining information.
3. The entry coordinates.
4. The exit coordinates.
5. The shortest path represented by direction letters.

### Hexadecimal encoding

Each cell is represented by a single hexadecimal digit.

The four least significant bits represent the cell walls:

| Direction | Constant | Bit value |
|---|---|---:|
| North | `NORTH` | 1 |
| East | `EAST` | 2 |
| South | `SOUTH` | 4 |
| West | `WEST` | 8 |

A set bit (`1`) means that the corresponding wall is closed.

A cleared bit (`0`) means that the wall is open.

The four values are combined using bitwise operations to produce the hexadecimal representation of each cell.

### Solution representation

The shortest path is represented by a sequence of direction letters:

| Letter | Direction |
|---|---|
| `N` | North |
| `E` | East |
| `S` | South |
| `W` | West |

Each letter represents one movement from a cell to an adjacent cell.

## Reusable Package: mazegen

The maze generation engine is separated from the main application into a reusable Python package called `mazegen`.

This separation allows the maze generator to be imported and used independently of the terminal interface and configuration system.

The package provides the `MazeGenerator` class.

### Importing the package

```python
from mazegen import MazeGenerator
```

The package also exposes the `EAST` and `SOUTH` constants.

### Creating a maze

A generator instance is created by providing the maze dimensions, entry, exit, generation mode and seed.

Example:

```python
from mazegen import MazeGenerator

maze = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit_=(19, 14),
    perfect=True,
    seed=42
)
```

### Generating the maze

Call `generate()` to create the maze and calculate its shortest path:

```python
maze.generate()
```

### Accessing the generated maze

The generator provides attributes to access the maze configuration and generated data.

| Attribute | Description |
|---|---|
| `width` | Maze width. |
| `height` | Maze height. |
| `entry` | Entry coordinates. |
| `exit_` | Exit coordinates. |
| `perfect` | Selected generation mode. |
| `seed` | Random seed used by the generator. |
| `grid` | Internal grid containing the wall information. |
| `solution` | Shortest path represented by direction letters. |
| `solution_cells` | Coordinates of the cells belonging to the shortest path. |
| `pattern_cells` | Coordinates occupied by the 42 pattern. |
| `pattern_drawn` | Indicates whether the 42 pattern was placed. |

### Main methods

| Method | Description |
|---|---|
| `generate()` | Generates the maze and calculates its shortest path. |
| `to_hex_rows()` | Returns the maze as a list of hexadecimal strings, one per row. |
| `has_wall(x, y, direction)` | Checks whether a cell has a wall in the specified direction. |
| `dead_ends()` | Returns the coordinates of cells with exactly one open passage. |
| `count_loops()` | Calculates the number of independent loops in the maze. |

### Example: generating and exporting a maze

```python
from mazegen import MazeGenerator

maze = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit_=(19, 14),
    perfect=True,
    seed=42
)

maze.generate()

for row in maze.to_hex_rows():
    print(row)

print("Shortest path:", maze.solution)
```

## Makefile

The project includes a Makefile to simplify common development tasks.

A Makefile defines a set of targets (also called rules). Each target executes one or more commands, allowing frequently used operations to be launched with a short command instead of typing everything manually.

All commands must be executed from the project root directory.

### `make install`

Installs the development dependencies required by the project.

It executes:

```bash
python3 -m pip install --upgrade pip
python3 -m pip install flake8 mypy build pytest
```

The first command updates pip to the latest available version.

The second installs the tools used for code quality checks, type checking, package building and automated testing.

### `make run`

Starts the main application:

```bash
python3 a_maze_ing.py config.txt
```

It uses `config.txt` as the configuration file.

### `make debug`

Starts the application through Python's built-in debugger, `pdb`:

```bash
python3 -m pdb a_maze_ing.py config.txt
```

The debugger allows developers to pause execution, inspect variables, follow the program step by step and investigate errors.

### `make clean`

Removes temporary files and development caches generated during execution and development.

It removes:

- `__pycache__` directories: Python bytecode caches.
- `.mypy_cache`: mypy's cache.
- `.pytest_cache`: pytest's cache.
- `build/`: temporary package build files.
- `dist/`: generated distribution files.
- `*.egg-info`: package metadata directories.

The `.venv` directory is excluded from the recursive cache cleanup.

This target helps keep the project directory clean without removing the source code.

### `make lint`

Runs the project's standard code quality checks:

```bash
flake8 .
mypy . --warn-return-any --warn-unused-ignores \
    --ignore-missing-imports --disallow-untyped-defs \
    --check-untyped-defs
```

It performs two separate checks.

**flake8**

Checks Python files throughout the project for style violations and common programming errors.

**mypy**

Performs static type checking using the type annotations in the source code.

The options used are:

| Option | Purpose |
|---|---|
| `--warn-return-any` | Warns when a function returns a value with type `Any`. |
| `--warn-unused-ignores` | Warns when a `# type: ignore` comment is unnecessary. |
| `--ignore-missing-imports` | Ignores missing type information for imported modules. |
| `--disallow-untyped-defs` | Requires function and method definitions to include type annotations. |
| `--check-untyped-defs` | Checks the bodies of functions even when they lack type annotations. |

### `make lint-strict`

Runs the same flake8 check and then executes:

```bash
mypy . --strict
```

The `--strict` option enables a broader set of mypy checks than the standard lint target.

This target provides an additional, more restrictive static type analysis.

### `make build`

Builds the reusable Python package using the `build` module:

```bash
python3 -m build
```

The build process generates two distribution formats inside the `dist/` directory:

- **Wheel (`.whl`):** A built Python distribution that can be installed using pip.
- **Source distribution (`.tar.gz`):** An archive containing the package source and the files required to build it.

The Makefile then copies both generated distributions from `dist/` to the project root directory.

These files allow the `mazegen` package to be distributed and installed independently of the main application.

## Project Structure

The project is organized into separate modules to keep configuration handling, maze generation and terminal rendering independent.

```text
A-MAZE-ING/
│
├── a_maze_ing.py
├── maze_config.py
├── maze_display.py
├── config.txt
├── Makefile
├── README.md
├── LICENSE.md
├── pyproject.toml
│
└── mazegen/
    ├── __init__.py
    ├── constants.py
    └── maze_generator.py
```

### Main files

| File | Responsibility |
|---|---|
| `a_maze_ing.py` | Main entry point. Loads the configuration, creates the maze, exports the result and launches the terminal menu. |
| `maze_config.py` | Reads, parses and validates the configuration file. |
| `maze_display.py` | Renders the maze in the terminal and manages the interactive menu. |
| `config.txt` | Contains the parameters used to generate the maze. |
| `Makefile` | Defines commands for installation, execution, debugging, cleaning, code checks, testing and package building. |
| `pyproject.toml` | Defines the Python package build and distribution configuration. |
| `LICENSE.md` | Contains the project's license. |
| `README.md` | Provides project documentation. |

### The `mazegen` package

| File | Responsibility |
|---|---|
| `__init__.py` | Defines the package's public imports. |
| `constants.py` | Defines wall bit values, movement directions and the 42 pattern. |
| `maze_generator.py` | Implements the `MazeGenerator` class and the maze generation algorithms. |

## Team

This project was developed collaboratively by:

- **jurdiale** — Configuration management, main application and terminal interface.
- **pabfajar** — Maze generation package and Makefile.

Both contributors worked on project integration and development.

## License

This project is distributed under the MIT License.

See `LICENSE.md` for the complete license text.

## Resources and AI Usage

The official A-Maze-ing project subject and Python documentation were used as technical references.

AI assistance was used during development for:

- Debugging and investigating errors.
- Reviewing code and discussing possible solutions.
- Preparing and improving project documentation.

The project implementation and integration were developed by the team.