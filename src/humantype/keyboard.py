"""Key lifecycle engine — press/hold/release with rollover simulation."""

import time

from .backends.base import KeyboardBackend
from .timing import compute_hold_duration, compute_rollover
from .typos import base_key, needs_shift


def execute_char(
    char: str,
    inter_key_delay: float,
    backend: KeyboardBackend,
    prev_release_pending: dict | None = None,
) -> dict | None:
    """Execute a full keystroke with realistic timing.

    Handles shift for uppercase/symbols, hold duration, and key rollover.
    Returns a pending release event for rollover with the next character,
    or None if no rollover.
    """
    # Release previous key if there's a pending release (rollover from last char)
    if prev_release_pending:
        _do_release(prev_release_pending, backend)

    hold = compute_hold_duration(char)
    rollover = compute_rollover(inter_key_delay)

    if needs_shift(char):
        _type_shifted(char, hold, backend)
        return None  # no rollover across shifted chars (too complex)

    if char == "\n":
        backend.press_key("enter")
        time.sleep(hold)
        backend.release_key("enter")
        return None

    if char == "\t":
        backend.press_key("tab")
        time.sleep(hold)
        backend.release_key("tab")
        return None

    # Normal character
    backend.press_key(char)

    if rollover > 0:
        # Schedule release for after the next key starts
        return {"key": char, "delay_before_release": hold}
    else:
        time.sleep(hold)
        backend.release_key(char)
        return None


def execute_backspace(backend: KeyboardBackend) -> None:
    """Type a backspace with realistic timing."""
    hold = compute_hold_duration("a") * 0.8  # backspace is usually quick
    backend.press_key("backspace")
    time.sleep(hold)
    backend.release_key("backspace")


def flush_pending(pending: dict | None, backend: KeyboardBackend) -> None:
    """Release any pending key from rollover."""
    if pending:
        _do_release(pending, backend)


def _type_shifted(char: str, hold: float, backend: KeyboardBackend) -> None:
    """Type a character that requires shift."""
    key = base_key(char)

    # Shift down -> small pause -> key down -> hold -> key up -> small pause -> shift up
    backend.press_key("shift")
    time.sleep(hold * 0.3)

    backend.press_key(key)
    time.sleep(hold)
    backend.release_key(key)

    time.sleep(hold * 0.2)
    backend.release_key("shift")


def _do_release(pending: dict, backend: KeyboardBackend) -> None:
    """Execute a pending key release."""
    remaining = pending.get("delay_before_release", 0.02)
    if remaining > 0:
        time.sleep(remaining)
    backend.release_key(pending["key"])
