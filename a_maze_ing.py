"""Main program: reads the configuration, generates and displays the maze.

Usage::

    python3 a_maze_ing.py config.txt
"""

import sys

from maze_config import Config, ConfigError, load_config
from maze_display import run_menu
from mazegen import MazeGenerator


def build_maze(config: Config, seed: int | None) -> MazeGenerator:
    """Create and generate a maze using the configuration values."""
    gen = MazeGenerator(config.width, config.height, config.entry,
                        config.exit_, config.perfect, seed)
    gen.generate()
    return gen


def write_output(gen: MazeGenerator, path: str) -> None:
    """Save the maze to a file using the subject format."""
    with open(path, "w", encoding="utf-8") as file:
        for row in gen.to_hex_rows():
            file.write(row + "\n")
        file.write("\n")
        file.write(f"{gen.entry[0]},{gen.entry[1]}\n")
        file.write(f"{gen.exit_[0]},{gen.exit_[1]}\n")
        file.write(gen.solution + "\n")


def main(argv: list[str]) -> int:
    """Entry point. Returns 0 if everything goes well,
    and 1 if an error occurs."""
    if len(argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return 1
    try:
        config = load_config(argv[1])
    except ConfigError as err:
        print(f"Configuration error: {err}", file=sys.stderr)
        return 1
    try:
        gen = build_maze(config, config.seed)
        write_output(gen, config.output_file)
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    except OSError as err:
        print(f"Error writing '{config.output_file}': "
              f"{err.strerror or err}", file=sys.stderr)
        return 1

    def regenerate() -> MazeGenerator:
        """Generate a new maze with a random seed and save it."""
        new_gen = build_maze(config, None)
        write_output(new_gen, config.output_file)
        return new_gen

    try:
        run_menu(gen, regenerate)
    except Exception as err:    # ultimate safety net: never a traceback
        print(f"Unexpected error: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except KeyboardInterrupt:       # Ctrl-C whenever
        print("\nDisrupted.", file=sys.stderr)
        sys.exit(130)
