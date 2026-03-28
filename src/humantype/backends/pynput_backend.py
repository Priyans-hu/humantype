"""pynput backend — cross-platform keystroke injection via SendInput / CGEvents."""

from pynput.keyboard import Controller, Key, KeyCode

from .base import KeyboardBackend

# Map special key names to pynput Key enums
_SPECIAL_KEYS: dict[str, Key] = {
    "backspace": Key.backspace,
    "enter": Key.enter,
    "tab": Key.tab,
    "space": Key.space,
    "shift": Key.shift,
    "shift_l": Key.shift,
    "shift_r": Key.shift_r,
    "ctrl": Key.ctrl,
    "alt": Key.alt,
    "escape": Key.esc,
    "delete": Key.delete,
    "up": Key.up,
    "down": Key.down,
    "left": Key.left,
    "right": Key.right,
}


class PynputBackend(KeyboardBackend):
    """Keystroke injection using pynput (SendInput on Windows, CGEvents on macOS)."""

    def __init__(self) -> None:
        self._controller = Controller()
        self._held_keys: list[Key | KeyCode] = []

    def press_key(self, key: str) -> None:
        pkey = self._resolve(key)
        self._controller.press(pkey)
        self._held_keys.append(pkey)

    def release_key(self, key: str) -> None:
        pkey = self._resolve(key)
        self._controller.release(pkey)
        if pkey in self._held_keys:
            self._held_keys.remove(pkey)

    def cleanup(self) -> None:
        for k in self._held_keys[:]:
            self._controller.release(k)
        self._held_keys.clear()

    @staticmethod
    def _resolve(key: str) -> Key | KeyCode:
        if key in _SPECIAL_KEYS:
            return _SPECIAL_KEYS[key]
        if len(key) == 1:
            return KeyCode.from_char(key)
        raise ValueError(f"Unknown key: {key!r}")
