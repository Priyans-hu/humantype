"""QWERTY finger assignments and per-finger speed multipliers."""

# Finger index: 0=L.pinky, 1=L.ring, 2=L.middle, 3=L.index,
#               6=R.index, 7=R.middle, 8=R.ring, 9=R.pinky
# (4,5 = thumbs, used for space)

FINGER: dict[str, int] = {
    # Left pinky
    "q": 0, "a": 0, "z": 0, "1": 0, "`": 0,
    # Left ring
    "w": 1, "s": 1, "x": 1, "2": 1,
    # Left middle
    "e": 2, "d": 2, "c": 2, "3": 2,
    # Left index (double column)
    "r": 3, "f": 3, "v": 3, "4": 3,
    "t": 3, "g": 3, "b": 3, "5": 3,
    # Right index (double column)
    "y": 6, "h": 6, "n": 6, "6": 6,
    "u": 6, "j": 6, "m": 6, "7": 6,
    # Right middle
    "i": 7, "k": 7, ",": 7, "8": 7,
    # Right ring
    "o": 8, "l": 8, ".": 8, "9": 8,
    # Right pinky (multiple keys)
    "p": 9, ";": 9, "/": 9, "0": 9,
    "-": 9, "=": 9, "[": 9, "]": 9,
    "'": 9, "\\": 9,
    # Space = thumb
    " ": 4,
}

# Speed multiplier per finger (lower = faster)
# Index fingers are fastest, pinkies are slowest
FINGER_SPEED: dict[int, float] = {
    0: 1.25,   # L.pinky — slowest
    1: 1.08,   # L.ring
    2: 0.95,   # L.middle
    3: 0.85,   # L.index — fastest
    4: 0.90,   # Thumb (space)
    5: 0.90,   # Thumb
    6: 0.85,   # R.index
    7: 0.95,   # R.middle
    8: 1.08,   # R.ring
    9: 1.25,   # R.pinky
}

# Hand assignment: 0=left, 1=right
HAND: dict[int, int] = {
    0: 0, 1: 0, 2: 0, 3: 0, 4: 0,
    5: 1, 6: 1, 7: 1, 8: 1, 9: 1,
}


def get_finger(char: str) -> int:
    """Get the finger index for a character."""
    return FINGER.get(char.lower(), 3)  # default to index finger


def get_hand(char: str) -> int:
    """Get the hand (0=left, 1=right) for a character."""
    return HAND[get_finger(char)]


def same_hand(a: str, b: str) -> bool:
    """Check if two characters are typed with the same hand."""
    return get_hand(a) == get_hand(b)
