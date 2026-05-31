"""
models.py — Data Models for Keyboard Events
============================================

Defines the core data structures used throughout the application:

- ``EventType``: Enum distinguishing PRESS from RELEASE events.
- ``KeyCategory``: Enum classifying keys into functional groups
  (alphanumeric, modifier, function key, navigation, special).
- ``KeyEvent``: Immutable dataclass carrying all metadata for a single
  keyboard event — key name, virtual-key code, scan code, timestamp,
  event type, and category.

Educational Note
----------------
When the OS delivers a keyboard event, it includes several pieces of
metadata:

* **Virtual-key code (VK):** A platform-independent identifier for
  the *logical* key (e.g. ``VK_A = 65``).  Two keyboards with
  different physical layouts will produce the same VK for the same
  logical key.
* **Scan code:** A hardware-level code that identifies the *physical*
  key on the keyboard.  The same physical key always produces the same
  scan code regardless of the active keyboard layout.
* **Timestamp:** The moment the event was generated, useful for
  calculating typing speed and key-hold duration.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional


class EventType(Enum):
    """Whether a key was pressed down or released."""

    PRESS = auto()
    RELEASE = auto()

    def __str__(self) -> str:
        return self.name


class KeyCategory(Enum):
    """Functional classification of a key.

    Grouping keys by category makes statistics more informative and
    helps learners understand that the OS treats different key classes
    differently (e.g. modifier keys can be held while other keys are
    pressed).
    """

    ALPHANUMERIC = auto()
    MODIFIER = auto()
    FUNCTION_KEY = auto()
    NAVIGATION = auto()
    SPECIAL = auto()

    def __str__(self) -> str:
        return self.name.replace("_", " ").title()


@dataclass(frozen=True)
class KeyEvent:
    """Immutable snapshot of a single keyboard event.

    Attributes:
        key_name:     Human-readable name of the key (e.g. ``'a'``,
                      ``'shift'``, ``'f5'``).
        event_type:   Whether this is a PRESS or RELEASE event.
        timestamp:    High-resolution monotonic time of the event
                      (seconds since an arbitrary epoch via
                      ``time.monotonic()``).
        wall_time:    Wall-clock time (``time.time()``) used for
                      display formatting.
        vk_code:      Virtual-key code reported by the OS, or *None*
                      if unavailable.
        scan_code:    Hardware scan code, or *None* if the platform
                      does not expose it.
        key_category: The functional group this key belongs to.
    """

    key_name: str
    event_type: EventType
    timestamp: float = field(default_factory=time.monotonic)
    wall_time: float = field(default_factory=time.time)
    vk_code: Optional[int] = None
    scan_code: Optional[int] = None
    key_category: KeyCategory = KeyCategory.SPECIAL

    def to_masked(self) -> KeyEvent:
        """Return a masked copy of the event if it is alphanumeric, for safe logging."""
        if self.key_category == KeyCategory.ALPHANUMERIC:
            return KeyEvent(
                key_name="*",
                event_type=self.event_type,
                timestamp=self.timestamp,
                wall_time=self.wall_time,
                vk_code=None,
                scan_code=None,
                key_category=self.key_category,
            )
        return self
