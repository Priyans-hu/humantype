"""Realistic typo generation and correction sequences."""

import random

from .models.layout import ADJACENCY, SHIFT_MAP


def inject_typos(text: str, typo_rate: float = 0.03) -> list[dict]:
    """Convert text into a sequence of typing actions, with typos injected.

    Each action is a dict:
        {"type": "char", "char": "a"}
        {"type": "backspace"}
        {"type": "pause", "duration": 0.3}  # "oh wait" moment
    """
    actions: list[dict] = []
    chars = list(text)
    i = 0

    while i < len(chars):
        char = chars[i]

        # Only inject typos on typeable characters
        base = char.lower()
        if base in ADJACENCY and random.random() < typo_rate:
            typo_kind = random.random()

            if typo_kind < 0.70:
                # Adjacent key typo (most common)
                actions.extend(_adjacent_typo(char))
            elif typo_kind < 0.90 and i + 1 < len(chars):
                # Transposition
                actions.extend(_transposition(chars[i], chars[i + 1]))
                i += 2
                continue
            else:
                # Double strike
                actions.extend(_double_strike(char))
        else:
            actions.append({"type": "char", "char": char})

        i += 1

    return actions


def _adjacent_typo(correct_char: str) -> list[dict]:
    """Type an adjacent wrong key, pause, backspace, retype correctly."""
    base = correct_char.lower()
    if base not in ADJACENCY or not ADJACENCY[base]:
        return [{"type": "char", "char": correct_char}]

    wrong = random.choice(ADJACENCY[base])
    # Preserve case
    if correct_char.isupper():
        wrong = wrong.upper()

    pause = random.uniform(0.15, 0.50)  # "noticing" delay

    return [
        {"type": "char", "char": wrong},
        {"type": "pause", "duration": pause},
        {"type": "backspace"},
        {"type": "char", "char": correct_char},
    ]


def _transposition(a: str, b: str) -> list[dict]:
    """Type two chars in wrong order, pause, backspace both, retype."""
    pause = random.uniform(0.20, 0.55)

    return [
        {"type": "char", "char": b},
        {"type": "char", "char": a},
        {"type": "pause", "duration": pause},
        {"type": "backspace"},
        {"type": "backspace"},
        {"type": "char", "char": a},
        {"type": "char", "char": b},
    ]


def _double_strike(char: str) -> list[dict]:
    """Accidentally type a character twice, then correct."""
    pause = random.uniform(0.10, 0.35)

    return [
        {"type": "char", "char": char},
        {"type": "char", "char": char},
        {"type": "pause", "duration": pause},
        {"type": "backspace"},
    ]


def needs_shift(char: str) -> bool:
    """Check if a character requires the shift key."""
    if char.isupper() and char.isalpha():
        return True
    return char in SHIFT_MAP


def base_key(char: str) -> str:
    """Get the physical key for a character (stripping shift)."""
    if char.isupper() and char.isalpha():
        return char.lower()
    return SHIFT_MAP.get(char, char)
