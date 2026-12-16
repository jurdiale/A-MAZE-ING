"""
Configuration file parser and validator for A-Maze-ing.
"""
from dataclasses import dataclass

# --------------------------------------------------
# CUSTOM EXCEPTIONS
# --------------------------------------------------

class ConfigError(Exception):
    """Base exception for configuration-related errors."""


class DuplicateConfig(ConfigError):
    """Raised when a configuration key appears more than once."""


class NoValidEntries(ConfigError):
    """Raised when the configuration file contains no valid entries."""


class EmptyKey(ConfigError):
    """Raised when a configuration entry has an empty key."""


class InvalidSyntax(ConfigError):
    """Raised when a configuration line has invalid syntax."""


class MissingConfig(ConfigError):
    """Raised when a mandatory configuration key is missing."""


class InvalidValue(ConfigError):
    """Raised when a configuration value is invalid."""


class ConfigFileError(ConfigError):
    """Raised when the configuration file cannot be read."""


# --------------------------------------------------
# CONFIGURATION KEYS
# --------------------------------------------------

MANDATORY_KEYS = {
    "WIDTH",
    "HEIGHT",
    "ENTRY",
    "EXIT",
    "OUTPUT_FILE",
    "PERFECT"
}

OPTIONAL_KEYS = {
    "SEED"
}

ALLOWED_KEYS = MANDATORY_KEYS | OPTIONAL_KEYS

Cell = tuple[int, int]

# --------------------------------------------------
# VALIDATED CONFIGURATION TYPE
# --------------------------------------------------

@dataclass(frozen=True)
class Config:
    """Define the expected types of validated configuration values."""

    width: int
    height: int
    entry: Cell
    exit_: Cell
    output_file: str
    perfect: bool
    seed: int | None


def load_config(path: str) -> Config:
    """
    Load a configuration file and return a validated Config object.

    Args:
        path: Path to the configuration file.

    Returns:
        A validated Config object.

    Raises:
        TypeError: If path is not a string.
        ValueError: If the path is empty.
        ConfigFileError: If the file cannot be read.
        ConfigError: If the configuration content is invalid.
    """

    # Check that the provided path is a string.
    if not isinstance(path, str):
        raise TypeError(
            "Configuration path must be a string."
        )

    # Check that the path is not empty or only whitespace.
    if not path.strip():
        raise ValueError(
            "Configuration file path cannot be empty."
        )

    try:
        # Open the file in read mode using UTF-8 encoding.
        # utf-8-sig also removes a possible BOM character at the beginning.
        with open(path, encoding="utf-8-sig") as file:

            # Read the entire file and split it into individual lines.
            # splitlines() removes the newline characters.
            lines = file.read().splitlines()

    # Handle the case where the file does not exist.
    except FileNotFoundError:
        raise ConfigFileError(
            f"Configuration file not found: {path}"
        ) from None

    # Handle the case where permission to read the file is denied.
    except PermissionError:
        raise ConfigFileError(
            f"Cannot read configuration file: {path}"
        ) from None

    # Handle files that cannot be decoded using UTF-8.
    except UnicodeDecodeError:
        raise ConfigFileError(
            f"Configuration file is not valid UTF-8: {path}"
        ) from None

    # Handle other operating system errors when accessing the file.
    except OSError as exc:
        raise ConfigFileError(
            f"Cannot access configuration file: {path}. {exc}"
        ) from exc

    # Send the lines to the parser for processing and validation.
    return parse_config(lines)
    

def parse_config(lines: list[str]) -> Config:
    """
    Parse configuration lines and validate the resulting configuration.

    Blank lines and comments are ignored.
    Keys are converted to uppercase.
    Unknown keys are ignored.

    Args:
        lines: Lines read from the configuration file.

    Returns:
        A validated Config object.

    Raises:
        InvalidSyntax: If a line has invalid syntax or an empty value.
        EmptyKey: If a configuration key is empty.
        DuplicateConfig: If a key appears more than once.
        NoValidEntries: If no recognized configuration entries are found.
        MissingConfig: If a mandatory configuration key is missing.
    """

    values: dict[str, str] = {}

    for number, raw in enumerate(lines, start=1):

        line = raw.strip()

        # Ignore blank lines and comments.
        if not line or line.startswith("#"):
            continue

        # Check that the line contains '='.
        if "=" not in line:
            raise InvalidSyntax(
                f"Line {number}: expected KEY=VALUE, got '{line}'"
            )

        # Separate key and value.
        key, value = line.split("=", 1)
        key = key.strip().upper()
        value = value.strip()

        # Check for an empty key.
        if not key:
            raise EmptyKey(
                f"Line {number}: configuration key cannot be empty"
            )

        # Ignore unknown configuration keys.
        if key not in ALLOWED_KEYS:
            continue

        # Check for duplicate keys.
        if key in values:
            raise DuplicateConfig(
                f"Line {number}: duplicate configuration key '{key}'"
            )

        # Check for an empty value.
        if not value:
            raise InvalidSyntax(
                f"Line {number}: '{key}' has no value"
            )

        values[key] = value

    # Check that at least one recognized entry was found.
    if not values:
        raise NoValidEntries(
            "Configuration file contains no valid entries"
        )

    return validate_config(values)


def validate_config(
    values: dict[str, str]
) -> Config:
    """
    Validate configuration keys and convert their values.

    Checks mandatory keys, converts numeric values,
    validates coordinates and converts PERFECT to a boolean.
    SEED is optional and defaults to None.

    Args:
        values: Raw configuration dictionary returned by parse_config().

    Returns:
        A Config object containing validated values.

    Raises:
        MissingConfig: If mandatory keys are missing.
        InvalidValue: If any configuration value is invalid.
    """

    # Check that all mandatory configuration keys are present.
    # set(values) obtains the keys currently available in the dictionary.
    # The difference identifies which mandatory keys are missing.
    missing = MANDATORY_KEYS - set(values)

    if missing:
        raise MissingConfig(
            f"Missing mandatory keys: {', '.join(sorted(missing))}"
        )

    # Convert WIDTH and HEIGHT from strings to integers.
    try:
        width = int(values["WIDTH"])
        height = int(values["HEIGHT"])

    except ValueError:
        raise InvalidValue(
            "WIDTH and HEIGHT must be integers."
        ) from None

    # Check that both dimensions are positive.
    if width <= 0 or height <= 0:
        raise InvalidValue(
            "WIDTH and HEIGHT must be positive integers."
        )

    # Convert ENTRY and EXIT into coordinate tuples.
    # parse_coordinates() also checks that they are inside the maze.
    entry = parse_coordinates(
        values["ENTRY"], "ENTRY", width, height
    )

    exit_point = parse_coordinates(
        values["EXIT"], "EXIT", width, height
    )

    # The entrance and exit cannot occupy the same cell.
    if entry == exit_point:
        raise InvalidValue(
            "ENTRY and EXIT must be different."
        )

    # Get the output filename and remove surrounding whitespace.
    output_file = values["OUTPUT_FILE"].strip()

    if not output_file:
        raise InvalidValue(
            "OUTPUT_FILE cannot be empty."
        )

    # Convert PERFECT into a boolean.
    # Only the strings TRUE and FALSE are accepted.
    perfect_value = values["PERFECT"].strip().lower()

    if perfect_value not in ("true", "false"):
        raise InvalidValue(
            "PERFECT must be TRUE or FALSE."
        )

    # The comparison returns True or False.
    perfect = perfect_value == "true"

    # SEED is optional. If it is absent, its value remains None.
    seed: int | None = None

    if "SEED" in values:
        try:
            seed = int(values["SEED"])

        except ValueError:
            raise InvalidValue(
                "SEED must be an integer."
            ) from None
        if not 0 <= seed < 2**32:
            raise InvalidValue(
                "SEED must be between 0 and 2^32 - 1."
        )

    # Create and return the validated configuration object.
    return Config(
        width=width,
        height=height,
        entry=entry,
        exit_=exit_point,
        output_file=output_file,
        perfect=perfect,
        seed=seed
    )


# --------------------------------------------------
# COORDINATE VALIDATION
# --------------------------------------------------

def parse_coordinates(
    value: str,
    key: str,
    width: int,
    height: int
) -> tuple[int, int]:
    """
    Convert and validate a coordinate pair.

    Coordinates must follow the x,y format and remain
    within the maze boundaries.

    Args:
        value: Raw coordinate value from the configuration.
        key: Name of the configuration key being validated.
        width: Width of the maze.
        height: Height of the maze.

    Returns:
        A tuple containing the x and y coordinates.

    Raises:
        InvalidValue: If the coordinates have an invalid format,
            are not integers or are outside the maze boundaries.
    """

    # Separate the coordinates using the comma as separator.
    # Example: "2,5" becomes ["2", "5"].
    parts = value.split(",")

    # A coordinate pair must contain exactly two elements.
    if len(parts) != 2:
        raise InvalidValue(
            f"{key} must have the format x,y."
        )

    try:
        # Remove surrounding spaces and convert each coordinate
        # from a string into an integer.
        x = int(parts[0].strip())
        y = int(parts[1].strip())

    # int() raises ValueError if the text cannot be converted.
    except ValueError:
        raise InvalidValue(
            f"{key} coordinates must be integers."
        ) from None

    # Check that both coordinates are inside the maze.
    # X ranges from 0 to width - 1.
    # Y ranges from 0 to height - 1.
    if not (0 <= x < width and 0 <= y < height):
        raise InvalidValue(
            f"{key} coordinates are outside the maze."
        )

    # Return the validated coordinates as a tuple of integers.
    return x, y
