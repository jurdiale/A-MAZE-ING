"""Terminal rendering and interactive menu for the A-Maze-ing project."""

from typing import Callable

from mazegen import MazeGenerator
from mazegen.constants import EAST, SOUTH

# ANSI terminal control codes
RESET = "\033[0m"
CLEAR = "\033[2J\033[H"


# Available wall background colors (name, ANSI code)
WALL_COLOURS: list[tuple[str, int]] = [
    ("white", 47),
    ("yellow", 43),
    ("green", 42),
    ("blue", 44),
    ("magenta", 45),
    ("grey", 100),
]

# Available 42 pattern background colors (name, ANSI code)
PATTERN_COLOURS: list[tuple[str, int]] = [
    ("grey", 100),
    ("bright yellow", 103),
    ("bright green", 102),
    ("bright blue", 104),
    ("bright white", 107),
]

ENTRY_CODE = 105       # Bright magenta
EXIT_CODE = 101        # Bright red
PATH_CODE = 106        # Bright cyan


MENU = """=== A-Maze-ing ===
1. Generate a new maze
2. Show / hide the shortest path
3. Change wall color
4. Change 42 pattern color
5. Exit"""


def paint(code: int) -> str:
    """Return a two-character colored block using an ANSI background code."""
    return f"\033[{code}m  {RESET}"


def render_maze(
    gen: MazeGenerator,
    show_path: bool,
    wall_code: int,
    pattern_code: int
) -> str:
    """Render the maze as an ANSI-colored string.

    Each maze cell occupies an odd coordinate (2x+1, 2y+1)
    on the canvas. Walls and passages between cells occupy
    the even coordinates.
    """
    cols = 2 * gen.width + 1
    rows = 2 * gen.height + 1

    canvas = [["wall"] * cols for _ in range(rows)]

    for y in range(gen.height):
        for x in range(gen.width):
            cx, cy = 2 * x + 1, 2 * y + 1

            if (x, y) in gen.pattern_cells:
                canvas[cy][cx] = "pattern"
                _join_pattern(gen, canvas, x, y)
                continue

            canvas[cy][cx] = "floor"

            if not gen.grid[y][x] & EAST:
                canvas[cy][cx + 1] = "floor"

            if not gen.grid[y][x] & SOUTH:
                canvas[cy + 1][cx] = "floor"

    if show_path:
        cells = gen.solution_cells

        for x, y in cells:
            canvas[2 * y + 1][2 * x + 1] = "path"

        for (ax, ay), (bx, by) in zip(cells, cells[1:]):
            canvas[ay + by + 1][ax + bx + 1] = "path"

    canvas[2 * gen.entry[1] + 1][2 * gen.entry[0] + 1] = "entry"
    canvas[2 * gen.exit_[1] + 1][2 * gen.exit_[0] + 1] = "exit"

    tiles = {
        "wall": paint(wall_code),
        "floor": "  ",
        "pattern": paint(pattern_code),
        "path": paint(PATH_CODE),
        "entry": paint(ENTRY_CODE),
        "exit": paint(EXIT_CODE),
    }

    return "\n".join(
        "".join(tiles[t] for t in row)
        for row in canvas
    )


def _join_pattern(
    gen: MazeGenerator,
    canvas: list[list[str]],
    x: int,
    y: int
) -> None:
    """Fill the gaps between adjacent 42 pattern cells.

    This makes neighboring pattern cells appear as a continuous block
    without modifying the actual maze structure.
    """
    cx, cy = 2 * x + 1, 2 * y + 1

    right = (x + 1, y) in gen.pattern_cells
    below = (x, y + 1) in gen.pattern_cells

    if right:
        canvas[cy][cx + 1] = "pattern"

    if below:
        canvas[cy + 1][cx] = "pattern"

    if right and below and (x + 1, y + 1) in gen.pattern_cells:
        canvas[cy + 1][cx + 1] = "pattern"


def run_menu(
    gen: MazeGenerator,
    regenerate: Callable[[], MazeGenerator]
) -> None:
    """Display the maze and handle menu choices until the user exits.

    Args:
        gen: The current maze generator instance.
        regenerate: A function that generates and returns a new maze.

    Ctrl-C and Ctrl-D terminate the menu without displaying a traceback.
    """
    show_path = False
    wall_index = 0
    pattern_index = 0
    message = ""

    try:
        while True:
            wall_name, wall_code = WALL_COLOURS[wall_index]
            pattern_name, pattern_code = PATTERN_COLOURS[pattern_index]

            print(
                CLEAR
                + render_maze(
                    gen,
                    show_path,
                    wall_code,
                    pattern_code
                )
            )

            if not gen.pattern_drawn:
                print(
                    "Warning: the maze is too small to draw "
                    "the 42 pattern (minimum 9x7)."
                )

            state = "visible" if show_path else "hidden"

            print(
                f"Seed: {gen.seed} | path: {state} | walls: "
                f"{wall_name} | 42: {pattern_name}"
            )

            print(MENU)

            if message:
                print(message)
                message = ""

            choice = input("Choose an option (1-5): ").strip()

            if choice == "1":
                try:
                    gen = regenerate()
                except (ValueError, OSError) as err:
                    message = f"Error: {err}"

            elif choice == "2":
                show_path = not show_path

            elif choice == "3":
                wall_index = (
                    wall_index + 1
                ) % len(WALL_COLOURS)

            elif choice == "4":
                pattern_index = (
                    pattern_index + 1
                ) % len(PATTERN_COLOURS)

            elif choice == "5":
                return

            else:
                message = f"Invalid option: '{choice}'"

    except (EOFError, KeyboardInterrupt):
        print()
        return
