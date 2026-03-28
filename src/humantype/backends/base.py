"""Abstract backend interface for OS-level keystroke injection."""

from abc import ABC, abstractmethod


class KeyboardBackend(ABC):
    """Base class for keystroke injection backends."""

    @abstractmethod
    def press_key(self, key: str) -> None:
        """Send a key-down event."""

    @abstractmethod
    def release_key(self, key: str) -> None:
        """Send a key-up event."""

    def tap_key(self, key: str, hold_duration: float = 0.08) -> None:
        """Press and release a key with a hold duration."""
        import time
        self.press_key(key)
        time.sleep(hold_duration)
        self.release_key(key)

    def cleanup(self) -> None:
        """Release any held keys and clean up resources."""
