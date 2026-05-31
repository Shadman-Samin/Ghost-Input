"""
event_handler.py — Keyboard Event Handling
==========================================

Bridges the ``pynput`` library and the rest of the application.  The
``KeyboardEventHandler`` class registers callbacks with
``pynput.keyboard.Listener``, translates raw ``pynput`` key objects
into our own ``KeyEvent`` dataclass, and dispatches them to the
statistics collector and the console renderer.

Educational Note
----------------
**Callbacks and the Observer pattern:**

When you call ``pynput.keyboard.Listener(on_press=…, on_release=…)``,
you are *registering* two callback functions.  The listener runs a
background thread that hooks into the OS input subsystem.  Every time
the OS delivers a keyboard event, the listener calls the appropriate
callback **on its own thread**.

This is the *Observer* (or *Publish–Subscribe*) pattern in action:

1. The **subject** (OS keyboard subsystem) generates events.
2. The **observer** (our callback) is *registered* with the subject.
3. When an event occurs, the subject *notifies* all observers.

Because callbacks run on the listener thread, any shared mutable state
(like counters) must be thread-safe.  In CPython the GIL makes simple
counter increments safe, but in production code you would use a
``threading.Lock``.

**Key translation:**

``pynput`` represents keys in two ways:

* ``pynput.keyboard.Key`` — an enum for special keys (Shift, Ctrl,
  Esc, F1–F12, arrows, etc.).
* ``pynput.keyboard.KeyCode`` — a wrapper around a character or
  virtual-key code for "normal" keys.

We normalise both into a simple ``KeyEvent`` dataclass.
"""

from __future__ import annotations

import logging
import threading
import time
from typing import Callable, Optional

from pynput.keyboard import Key, KeyCode

from .config import AppConfig
from .models import EventType, KeyCategory, KeyEvent
from .statistics import SessionStatistics
from .ui_output import ConsoleRenderer

logger = logging.getLogger("keyboard_visualizer")


# ======================================================================
# Key classification helpers
# ======================================================================

_MODIFIER_KEYS = frozenset(
    {
        "shift",
        "shift_r",
        "shift_l",
        "ctrl",
        "ctrl_r",
        "ctrl_l",
        "alt",
        "alt_r",
        "alt_l",
        "alt_gr",
        "cmd",
        "cmd_r",
        "cmd_l",
    }
)

_NAVIGATION_KEYS = frozenset(
    {
        "up",
        "down",
        "left",
        "right",
        "home",
        "end",
        "page_up",
        "page_down",
        "insert",
        "delete",
    }
)

_FUNCTION_KEY_PREFIX = "f"  # f1 … f24


def classify_key(name: str) -> KeyCategory:
    """Determine the ``KeyCategory`` for a key name.

    Args:
        name: Lower-cased key name string.

    Returns:
        The appropriate ``KeyCategory`` enum member.
    """
    lower = name.lower()
    if lower in _MODIFIER_KEYS:
        return KeyCategory.MODIFIER
    if lower in _NAVIGATION_KEYS:
        return KeyCategory.NAVIGATION
    # Function keys: "f1" through "f24"
    if lower.startswith(_FUNCTION_KEY_PREFIX) and lower[1:].isdigit():
        return KeyCategory.FUNCTION_KEY
    if len(lower) == 1 and (lower.isalpha() or lower.isdigit()):
        return KeyCategory.ALPHANUMERIC
    return KeyCategory.SPECIAL


# ======================================================================
# Key metadata extraction
# ======================================================================


def _extract_key_name(key: Key | KeyCode) -> str:
    """Return a human-readable name for a ``pynput`` key object.

    Args:
        key: The key from the pynput callback.

    Returns:
        A string like ``'a'``, ``'shift'``, ``'f5'``, or ``'space'``.
    """
    if isinstance(key, Key):
        return key.name  # e.g. "shift", "esc", "f5"
    if isinstance(key, KeyCode):
        if key.char is not None:
            return key.char
        return f"<vk:{key.vk}>" if key.vk is not None else "<unknown>"
    return str(key)


def _extract_vk_code(key: Key | KeyCode) -> Optional[int]:
    """Extract the virtual-key code from a ``pynput`` key object."""
    if isinstance(key, KeyCode):
        return key.vk
    if isinstance(key, Key):
        try:
            return key.value.vk
        except AttributeError:
            return None
    return None


def _extract_scan_code(key: Key | KeyCode) -> Optional[int]:
    """Extract the scan code from a ``pynput`` key object (if available).

    Scan codes are platform-dependent.  On Windows, ``pynput`` sometimes
    exposes them via internal attributes; on other platforms they may
    not be available.
    """
    # pynput on Windows exposes _scan on KeyCode objects in some versions.
    for attr in ("_scan", "scan"):
        val = getattr(key, attr, None)
        if val is not None:
            return int(val)
    # For Key enum members, try the inner value.
    if isinstance(key, Key):
        inner = getattr(key, "value", None)
        if inner is not None:
            for attr in ("_scan", "scan"):
                val = getattr(inner, attr, None)
                if val is not None:
                    return int(val)
    return None


# ======================================================================
# Main handler class
# ======================================================================


class KeyboardEventHandler:
    """Translates ``pynput`` callbacks into ``KeyEvent`` objects and
    dispatches them to the statistics collector and console renderer.

    Args:
        stats:    The ``SessionStatistics`` instance to record events.
        renderer: The ``ConsoleRenderer`` instance to display events.
        config:   Application configuration.
        on_exit:  Optional callback invoked when the exit key is pressed.
    """

    def __init__(
        self,
        stats: SessionStatistics,
        renderer: ConsoleRenderer,
        config: Optional[AppConfig] = None,
        on_exit: Optional[Callable[[], None]] = None,
    ) -> None:
        self._stats = stats
        self._renderer = renderer
        self._config = config or AppConfig.default()
        self._on_exit = on_exit
        self._lock = threading.Lock()

    # ------------------------------------------------------------------
    # pynput callbacks
    # ------------------------------------------------------------------

    def on_press(self, key: Key | KeyCode) -> Optional[bool]:
        """Callback invoked by ``pynput`` when a key is pressed.

        Args:
            key: The ``pynput`` key object.

        Returns:
            ``False`` to stop the listener when the exit key is pressed,
            otherwise ``None`` (continue listening).
        """
        try:
            name = _extract_key_name(key)

            # Check for exit key.
            if name.lower() == self._config.exit_key.lower():
                self._renderer.render_shutdown()
                if self._on_exit:
                    self._on_exit()
                return False  # Tells pynput to stop the listener.

            event = KeyEvent(
                key_name=name,
                event_type=EventType.PRESS,
                timestamp=time.monotonic(),
                wall_time=time.time(),
                vk_code=_extract_vk_code(key),
                scan_code=_extract_scan_code(key),
                key_category=classify_key(name),
            )

            with self._lock:
                self._stats.record_event(event)
            self._renderer.render_event(event)

        except Exception:
            logger.exception("Error processing key-press event")

        return None

    def on_release(self, key: Key | KeyCode) -> None:
        """Callback invoked by ``pynput`` when a key is released.

        Args:
            key: The ``pynput`` key object.
        """
        try:
            name = _extract_key_name(key)
            event = KeyEvent(
                key_name=name,
                event_type=EventType.RELEASE,
                timestamp=time.monotonic(),
                wall_time=time.time(),
                vk_code=_extract_vk_code(key),
                scan_code=_extract_scan_code(key),
                key_category=classify_key(name),
            )

            with self._lock:
                self._stats.record_event(event)
            self._renderer.render_event(event)

        except Exception:
            logger.exception("Error processing key-release event")
