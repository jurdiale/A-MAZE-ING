NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8

ALL_WALLS = 15

MOVES = {
    NORTH: (0, -1),
    EAST: (1, 0),
    SOUTH: (0, 1),
    WEST: (-1, 0)
}

OPPOSITE = {
    NORTH: SOUTH,
    EAST: WEST,
    SOUTH: NORTH,
    WEST: EAST
}

LETTERS = {
    NORTH: "N",
    EAST: "E",
    SOUTH: "S",
    WEST: "W"
}

PATTERN_42 = [
    "X...XXX",
    "X.....X",
    "XXX.XXX",
    "..X.X..",
    "..X.XXX"
]
