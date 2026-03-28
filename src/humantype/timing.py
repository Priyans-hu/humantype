"""Human-like timing engine — Perlin noise, per-finger speed, fatigue, bursts."""

import math
import random

from .models.finger_map import FINGER_SPEED, get_finger, same_hand


# ---------------------------------------------------------------------------
# Simplex-style 1D noise (no external dependency)
# ---------------------------------------------------------------------------
_PERM = list(range(256))
random.shuffle(_PERM)
_PERM = _PERM + _PERM  # double for overflow


def _grad1(h: int, x: float) -> float:
    return x if (h & 1) == 0 else -x


def perlin1d(x: float) -> float:
    """Simple 1D Perlin noise, returns value in roughly [-1, 1]."""
    xi = int(math.floor(x)) & 255
    xf = x - math.floor(x)
    u = xf * xf * (3.0 - 2.0 * xf)  # smoothstep
    return _grad1(_PERM[xi], xf) * (1.0 - u) + _grad1(_PERM[xi + 1], xf - 1.0) * u


def _octave_noise(x: float, octaves: int = 2) -> float:
    """Multi-octave Perlin noise for richer variation."""
    val = 0.0
    amp = 1.0
    freq = 1.0
    max_amp = 0.0
    for _ in range(octaves):
        val += perlin1d(x * freq) * amp
        max_amp += amp
        amp *= 0.5
        freq *= 2.0
    return val / max_amp


# ---------------------------------------------------------------------------
# Timing model
# ---------------------------------------------------------------------------
class TimingConfig:
    """All tunables for the timing engine."""

    def __init__(
        self,
        wpm: float = 65.0,
        fatigue: bool = True,
        fatigue_factor: float = 0.15,
        noise_scale: float = 0.06,
        noise_amplitude: float = 0.30,
    ) -> None:
        self.base_delay = 60.0 / (wpm * 5.0)  # seconds per character
        self.fatigue = fatigue
        self.fatigue_factor = fatigue_factor
        self.noise_scale = noise_scale
        self.noise_amplitude = noise_amplitude
        # Random seed offset so each run feels different
        self._offset = random.uniform(0, 10000)


def compute_delay(
    prev_char: str | None,
    curr_char: str,
    position: int,
    text_length: int,
    config: TimingConfig,
) -> float:
    """Compute the inter-key delay for a single character."""

    base = config.base_delay

    # --- Layer 1: Perlin noise (smooth, organic drift) ---
    noise_val = _octave_noise((position + config._offset) * config.noise_scale)
    perlin_factor = 1.0 + config.noise_amplitude * noise_val

    # --- Layer 2: Per-finger speed ---
    finger = get_finger(curr_char)
    finger_factor = FINGER_SPEED.get(finger, 1.0)

    # --- Layer 3: Same-hand penalty ---
    hand_factor = 1.0
    if prev_char and prev_char.strip() and curr_char.strip():
        if same_hand(prev_char, curr_char):
            hand_factor = 1.12  # same hand consecutive = slower
        else:
            hand_factor = 0.92  # alternating hands = faster

    # --- Layer 4: Burst typing (mid-word faster) ---
    burst_factor = 1.0
    if curr_char == " ":
        burst_factor = 1.15  # slight pause at word boundary
    elif prev_char == " ":
        burst_factor = 1.10  # starting a new word
    elif prev_char and prev_char.isalpha() and curr_char.isalpha():
        burst_factor = 0.90  # mid-word flow

    # --- Layer 5: Thinking pauses ---
    pause = _thinking_pause(prev_char, curr_char)

    # --- Layer 6: Fatigue ---
    fatigue_mult = 1.0
    if config.fatigue and text_length > 0:
        progress = position / max(text_length, 1)
        fatigue_mult = 1.0 + config.fatigue_factor * progress

    delay = base * perlin_factor * finger_factor * hand_factor * burst_factor * fatigue_mult
    delay += pause

    # Add micro-jitter so it's never perfectly smooth
    delay *= random.uniform(0.92, 1.08)

    return max(delay, 0.008)  # floor at 8ms


def _thinking_pause(prev_char: str | None, curr_char: str) -> float:
    """Extra pause at sentence boundaries, commas, newlines."""
    if prev_char is None:
        return 0.0

    if prev_char in ".!?":
        return random.uniform(0.30, 0.80)  # end of sentence
    if prev_char == "\n":
        return random.uniform(0.20, 0.60)  # new line / paragraph
    if prev_char == ",":
        return random.uniform(0.08, 0.22)  # comma pause
    if prev_char == ":":
        return random.uniform(0.12, 0.30)
    return 0.0


def compute_hold_duration(char: str) -> float:
    """How long a key stays pressed (keydown to keyup)."""
    finger = get_finger(char)
    # Pinkies hold longer, index fingers are snappier
    base = {0: 0.095, 1: 0.082, 2: 0.072, 3: 0.060,
            4: 0.070, 5: 0.070,
            6: 0.060, 7: 0.072, 8: 0.082, 9: 0.095}.get(finger, 0.075)
    return base * random.uniform(0.75, 1.30)


def compute_rollover(delay: float) -> float:
    """How much the next keydown overlaps with the current keyup.

    Returns a value between 0 and delay. If > 0, the next key is pressed
    before the current one is released.
    """
    if delay < 0.04:
        return 0.0  # too fast for rollover
    overlap_ratio = random.uniform(0.10, 0.35)
    return delay * overlap_ratio
