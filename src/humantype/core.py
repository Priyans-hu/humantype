"""Core orchestrator — wires timing, typos, and keyboard together."""

import sys
import time
from dataclasses import dataclass

from .backends.base import KeyboardBackend
from .keyboard import execute_backspace, execute_char, flush_pending
from .timing import TimingConfig, compute_delay
from .typos import inject_typos


@dataclass
class Config:
    """Top-level configuration for humantype."""
    wpm: float = 65.0
    typo_rate: float = 0.03
    fatigue: bool = True
    start_delay: float = 3.0
    dry_run: bool = False


def type_text(text: str, backend: KeyboardBackend, config: Config) -> None:
    """Type the given text with human-like behavior."""

    timing = TimingConfig(
        wpm=config.wpm,
        fatigue=config.fatigue,
    )

    # Generate action sequence (with typos injected)
    actions = inject_typos(text, config.typo_rate)
    total = len(actions)

    prev_char: str | None = None
    pending_release: dict | None = None
    position = 0

    for action in actions:
        if action["type"] == "char":
            char = action["char"]
            delay = compute_delay(prev_char, char, position, total, timing)

            if config.dry_run:
                _dry_run_print(action, delay)
            else:
                time.sleep(delay)
                pending_release = execute_char(
                    char, delay, backend, pending_release
                )

            prev_char = char
            position += 1

        elif action["type"] == "backspace":
            delay = compute_delay(prev_char, " ", position, total, timing) * 0.6

            if config.dry_run:
                _dry_run_print(action, delay)
            else:
                flush_pending(pending_release, backend)
                pending_release = None
                time.sleep(delay)
                execute_backspace(backend)

            position += 1

        elif action["type"] == "pause":
            duration = action["duration"]
            if config.dry_run:
                _dry_run_print(action, duration)
            else:
                flush_pending(pending_release, backend)
                pending_release = None
                time.sleep(duration)

    # Release any final pending key
    if not config.dry_run:
        flush_pending(pending_release, backend)


def countdown(seconds: float) -> None:
    """Visual countdown before typing starts."""
    secs = int(seconds)
    for i in range(secs, 0, -1):
        sys.stderr.write(f"\rStarting in {i}...")
        sys.stderr.flush()
        time.sleep(1)
    sys.stderr.write("\rTyping!        \n")
    sys.stderr.flush()


def _dry_run_print(action: dict, delay: float) -> None:
    """Print keystroke events instead of injecting them."""
    atype = action["type"]
    if atype == "char":
        char = action["char"]
        display = repr(char) if char in ("\n", "\t", " ") else char
        print(f"  [{delay*1000:6.1f}ms] KEY {display}")
    elif atype == "backspace":
        print(f"  [{delay*1000:6.1f}ms] BACKSPACE")
    elif atype == "pause":
        print(f"  [{delay*1000:6.1f}ms] PAUSE (thinking)")
