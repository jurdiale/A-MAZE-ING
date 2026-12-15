
import random
from collections import deque

from .constants import (
    NORTH,
    EAST,
    SOUTH,
    WEST,
    ALL_WALLS,
    MOVES,
    OPPOSITE,
    LETTERS,
    PATTERN_42
)


class MazeGenerator:
    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit_: tuple[int, int],
        perfect: bool,
        seed: int | None
    ) -> None:

        # Basic configuration
        self.width = width
        self.height = height
        self.entry = entry
        self.exit_ = exit_
        self.perfect = perfect

        # Random number generator
        if seed is None:
            seed = random.randrange(2**32)

        self.seed = seed
        self.rng = random.Random(self.seed)

        # Maze center
        self.centre = (
            (width - 1) // 2,
            (height - 1) // 2
        )

        # Maze structures
        self.grid: list[list[int]] = []
        self.pattern_cells: set[tuple[int, int]] = set()
        self.pattern_drawn = False

        # Solution
        self.solution = ""
        self.solution_cells: list[tuple[int, int]] = []

        self.check_parameters()


    def check_parameters(self) -> None:
        """Validate the maze configuration."""

        # Check maze dimensions
        if type(self.width) is not int or type(self.height) is not int:
            raise ValueError("Maze dimensions must be integers.")

        if self.width <= 0 or self.height <= 0:
            raise ValueError("Maze dimensions must be positive.")

        # Check entry and exit coordinates
        for position in (self.entry, self.exit_):

            if not isinstance(position, tuple) or len(position) != 2:
                raise ValueError(
                    "Entry and exit must be (x, y) coordinates."
                )

            x, y = position

            if type(x) is not int or type(y) is not int:
                raise ValueError("Coordinates must be integers.")

            if not (0 <= x < self.width and 0 <= y < self.height):
                raise ValueError("Entry or exit is outside the maze.")

        # Entry and exit must be different
        if self.entry == self.exit_:
            raise ValueError("Entry and exit must be different.")

        # Check generation mode
        if type(self.perfect) is not bool:
            raise ValueError("PERFECT must be a boolean value.")

        # Check random seed
        if type(self.seed) is not int or not (0 <= self.seed < 2**32):
            raise ValueError("Seed must be an integer between 0 and 2^32 - 1.")


    def generate(self) -> None:

        self.grid = [
            [ALL_WALLS for _ in range(self.width)]
            for _ in range(self.height)
        ]
        self.place_pattern()
        self.carve()

        if not self.check_connectivity():
            raise ValueError("Generated maze is not fully connected.")

        if self.perfect:
            if self.count_loops() != 0:
                raise ValueError("Perfect maze contains loops.")
        else:
            self.add_loops()
            if not self.check_pacman_positions():
                raise ValueError(
                    "Pac-Man maze has invalid corner or centre positions."
                )

        if not self.check_connectivity():
            raise ValueError("Generated maze is not fully connected.")

        self.find_solution()


    def has_wall(self, x: int, y: int, direction: int) -> bool:
        """Check whether a cell has a wall in a given direction."""

        return (self.grid[y][x] & direction) != 0


    def open(self, x: int, y: int, direction: int) -> None:
        """Open a wall between two adjacent cells."""

        dx, dy = MOVES[direction]
        nx = x + dx
        ny = y + dy

        # Debug: check current cell
        if not (0 <= x < self.width and 0 <= y < self.height):
            print("Invalid current cell:", x, y)
            print("Maze dimensions:", self.width, self.height)
            raise ValueError("Current cell is outside the maze.")

        # Debug: check neighbouring cell
        if not (0 <= nx < self.width and 0 <= ny < self.height):
            print("Invalid neighbour cell:", nx, ny)
            print("Current cell:", x, y)
            print("Direction:", direction)
            raise ValueError("Neighbour cell is outside the maze.")

        # Debug: check grid dimensions
        if len(self.grid) != self.height:
            print("Incorrect number of grid rows:", len(self.grid))

        if len(self.grid[y]) != self.width:
            print("Incorrect number of columns:", len(self.grid[y]))

        self.grid[y][x] &= ~direction
        self.grid[ny][nx] &= ~OPPOSITE[direction]


    def close(self, x: int, y: int, direction: int) -> None:
        """Close a wall between two adjacent cells."""

        dx, dy = MOVES[direction]
        nx = x + dx
        ny = y + dy

        self.grid[y][x] |= direction
        self.grid[ny][nx] |= OPPOSITE[direction]


    def is_free(self, x: int, y: int) -> bool:
        """Check whether a cell is inside the maze and not blocked."""

        return (
            0 <= x < self.width
            and 0 <= y < self.height
            and (x, y) not in self.pattern_cells
        )


    def open_count(self, x: int, y: int) -> int:
        """Count the open doors of a cell."""

        directions = (NORTH, EAST, SOUTH, WEST)

        return sum(
            not self.has_wall(x, y, direction)
            for direction in directions
        )


    def to_hex_rows(self) -> list[str]:
        """Convert each grid row into uppercase hexadecimal characters."""

        return [
            "".join(format(cell, "X") for cell in row)
            for row in self.grid
        ]


    def dead_ends(self) -> list[tuple[int, int]]:
        """Return free cells with exactly one open door."""

        dead_ends = []

        for y in range(self.height):
            for x in range(self.width):

                if not self.is_free(x, y):
                    continue

                if self.open_count(x, y) == 1:
                    dead_ends.append((x, y))

        return dead_ends


    def count_loops(self) -> int:
        """Calculate the number of independent cycles in the maze."""

        doors = 0
        free = 0

        for y in range(self.height):
            for x in range(self.width):

                if not self.is_free(x, y):
                    continue

                free += 1

                if not self.has_wall(x, y, EAST):
                    doors += 1

                if not self.has_wall(x, y, SOUTH):
                    doors += 1

        if free == 0:
            return 0

        return doors - free + 1


    def place_pattern(self) -> None:
        """Place the 42 pattern in the center of the maze."""

        self.pattern_cells = set()
        self.pattern_drawn = False

        rows = 5
        cols = 7

        left = self.centre[0] - (cols // 2)
        top = self.centre[1] - (rows // 2)

        fits = (
            left >= 1
            and top >= 1
            and left + cols <= self.width - 1
            and top + rows <= self.height - 1
        )

        if not fits:
            print(
                "Error: Maze is too small to place the 42 pattern. "
                "The pattern will be omitted."
            )
            return

        cells = {
            (left + c, top + r)
            for r, row in enumerate(PATTERN_42)
            for c, value in enumerate(row)
            if value == "X"
        }

        if self.entry in cells or self.exit_ in cells:
            raise ValueError("Entry or exit overlaps the 42 pattern.")

        self.pattern_cells = cells
        self.pattern_drawn = True


    def carve(self) -> None:
        """Generate the maze using randomized DFS and backtracking."""

        visited = {self.entry}
        stack = [self.entry]

        while stack:

            x, y = stack[-1]
            options = []

            for direction, (dx, dy) in MOVES.items():

                nx = x + dx
                ny = y + dy

                if self.is_free(nx, ny) and (nx, ny) not in visited:
                    options.append((direction, (nx, ny)))

            if not options:
                stack.pop()
                continue

            direction, next_cell = self.rng.choice(options)

            self.open(x, y, direction)

            visited.add(next_cell)
            stack.append(next_cell)

        expected_cells = self.width * self.height - len(self.pattern_cells)

        if len(visited) != expected_cells:
            raise ValueError("Cells cannot be connected.")


    def free_cells(self) -> list[tuple[int, int]]:
        """Return all free cells in the maze."""

        return [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if self.is_free(x, y)
        ]


    def shuffled(self, items: list) -> list:
        """Shuffle a list using the maze random generator."""

        self.rng.shuffle(items)
        return items


    def open_random_wall(self, x: int, y: int) -> bool:
        """Open a random valid wall without creating a 3x3 open block."""

        directions = self.shuffled(list(MOVES.keys()))

        for direction in directions:

            dx, dy = MOVES[direction]
            nx = x + dx
            ny = y + dy

            if not self.is_free(nx, ny):
                continue

            if not self.has_wall(x, y, direction):
                continue

            self.open(x, y, direction)

            if self.makes_open_block(x, y, nx, ny):
                self.close(x, y, direction)
                continue

            return True

        return False


    def add_loops(self) -> None:
        """Add alternative paths and reduce dead ends."""

        # First, try to eliminate existing dead ends
        dead_ends = self.shuffled(self.dead_ends())

        for x, y in dead_ends:

            if self.open_count(x, y) == 1:
                self.open_random_wall(x, y)

        # Ensure at least two independent loops
        while self.count_loops() < 2:

            opened = False

            for x, y in self.shuffled(self.free_cells()):

                if self.open_random_wall(x, y):
                    opened = True
                    break

            if not opened:
                raise ValueError(
                    "Maze too small to create two independent loops."
                )

        # Try again to reduce remaining dead ends
        while True:

            dead_ends = self.shuffled(self.dead_ends())
            opened = False

            for x, y in dead_ends:

                if self.open_count(x, y) == 1:
                    if self.open_random_wall(x, y):
                        opened = True

            if not opened:
                break

        if self.count_loops() < 2:
            raise ValueError("Pac-Man maze must contain at least two loops.")

        if len(self.dead_ends()) > 2:
            print(
                "Warning: Pac-Man maze contains more than "
                "two dead ends."
            )


    def makes_open_block(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int
    ) -> bool:
        """Check whether opening a connection creates a 3x3 open block."""

        for top in range(max(y1, y2) - 2, min(y1, y2) + 1):

            for left in range(max(x1, x2) - 2, min(x1, x2) + 1):

                if self.block_is_open(left, top):
                    return True

        return False


    def block_is_open(self, left: int, top: int) -> bool:
        """Check whether all internal walls of a 3x3 block are open."""

        if (
            left < 0
            or top < 0
            or left + 3 > self.width
            or top + 3 > self.height
        ):
            return False

        for y in range(top, top + 3):

            for x in range(left, left + 3):

                if x < left + 2 and self.has_wall(x, y, EAST):
                    return False

                if y < top + 2 and self.has_wall(x, y, SOUTH):
                    return False

        return True


    def find_solution(self) -> None:
        """Find the shortest path using BFS."""

        came_from = {self.entry: None}
        queue = deque([self.entry])

        while queue:

            x, y = queue.popleft()

            if (x, y) == self.exit_:
                break

            for direction, (dx, dy) in MOVES.items():

                nx = x + dx
                ny = y + dy
                next_cell = (nx, ny)

                if self.has_wall(x, y, direction):
                    continue

                if next_cell in came_from:
                    continue

                came_from[next_cell] = ((x, y), direction)
                queue.append(next_cell)

        if self.exit_ not in came_from:
            raise ValueError("No path between entry and exit.")

        letters = []
        cells = [self.exit_]

        step = came_from[self.exit_]

        while step is not None:

            previous, direction = step

            letters.append(LETTERS[direction])
            cells.append(previous)

            step = came_from[previous]

        self.solution = "".join(reversed(letters))
        self.solution_cells = list(reversed(cells))


    def check_connectivity(self) -> bool:
        """Check that all free cells are connected."""

        free_cells = self.free_cells()

        if not free_cells:
            return False

        visited = {free_cells[0]}
        queue = deque([free_cells[0]])

        while queue:

            x, y = queue.popleft()

            for direction, (dx, dy) in MOVES.items():

                nx = x + dx
                ny = y + dy
                next_cell = (nx, ny)

                if not self.is_free(nx, ny):
                    continue

                if self.has_wall(x, y, direction):
                    continue

                if next_cell in visited:
                    continue

                visited.add(next_cell)
                queue.append(next_cell)

        return len(visited) == len(free_cells)


    def check_pacman_positions(self) -> bool:
        """Check that the four corners and centre are open corridors."""

        positions = [
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1),
            self.centre
        ]

        for x, y in positions:

            if not self.is_free(x, y):
                return False

            if self.open_count(x, y) == 0:
                return False

        return True



    def check_pacman_positions(self) -> bool:
        """Check that the four corners and centre are open corridors."""

        positions = [
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1),
            self.centre
        ]

        for x, y in positions:

            if not self.is_free(x, y):
                return False

            if self.open_count(x, y) == 0:
                return False

        return True
