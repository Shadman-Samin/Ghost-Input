"""
ui_output.py — Console Rendering
=================================

Responsible for **all** visual output: the startup banner, real-time
event lines, and the final session summary.

Uses ``colorama`` so that ANSI colour codes work on Windows (which
does not natively support them in the classic ``cmd.exe`` console).

Educational Note
----------------
Separating *presentation* from *logic* is a key design principle (often
called the "Model–View" split).  By keeping all ``print()`` calls in
this module, the rest of the application is completely decoupled from
how events are displayed.  You could swap this console renderer for a
GUI, a web dashboard, or even a Braille display without changing the
event-handling code.
"""

from __future__ import annotations

import datetime
import sys
from typing import Optional

from .config import AppConfig
from .models import EventType, KeyEvent

# Colour constants (ANSI escape codes).
# When colours are disabled these are set to empty strings.
_RESET = "\033[0m"
_BOLD = "\033[1m"
_DIM = "\033[2m"

_CYAN = "\033[96m"
_GREEN = "\033[92m"
_YELLOW = "\033[93m"
_RED = "\033[91m"
_MAGENTA = "\033[95m"
_BLUE = "\033[94m"
_WHITE = "\033[97m"
_GRAY = "\033[90m"


class ConsoleRenderer:
    """Renders keyboard events and messages to the console.

    Args:
        config: Application configuration (controls colours,
                release-event visibility, etc.).
    """

    def __init__(self, config: Optional[AppConfig] = None) -> None:
        self._config = config or AppConfig.default()

        # Initialise colorama for Windows ANSI support.
        try:
            import colorama  # noqa: F811

            colorama.just_fix_windows_console()
        except ImportError:
            pass  # Colours will still work on most modern terminals.

        # If colours are disabled, neuter all codes.
        if not self._config.enable_colors:
            self._c = _NoColor()
        else:
            self._c = _Color()

    # ------------------------------------------------------------------
    # Banner
    # ------------------------------------------------------------------

    def render_banner(self) -> None:
        """Print the application startup banner."""
        c = self._c
        print()
        print(f"{c.cyan}{c.bold}{'═' * 62}{c.reset}")
        print(f"{c.cyan}{c.bold}  ⌨  KEYBOARD EVENT VISUALIZER{c.reset}")
        print(f"{c.cyan}{c.bold}{'═' * 62}{c.reset}")
        print()
        print(f"  {c.white}An educational tool for understanding keyboard events.{c.reset}")
        print()
        print(f"  {c.dim}• Events are displayed in real time as you type.{c.reset}")
        print(f"  {c.dim}• No keystrokes are stored, logged to files, or transmitted.{c.reset}")
        print(f"  {c.dim}• Only aggregate statistics (counts) are maintained.{c.reset}")
        print()
        print(
            f"  {c.yellow}{c.bold}Press ESC to stop and view the session summary.{c.reset}"
        )
        print()
        print(f"  {c.gray}{'─' * 58}{c.reset}")
        print(
            f"  {c.gray}{'TIMESTAMP':<16} {'EVENT':<9} {'KEY':<12} "
            f"{'VK':<8} {'SCAN':<8} {'CATEGORY'}{c.reset}"
        )
        print(f"  {c.gray}{'─' * 58}{c.reset}")
        sys.stdout.flush()

    # ------------------------------------------------------------------
    # Event Lines
    # ------------------------------------------------------------------

    def render_event(self, event: KeyEvent) -> None:
        """Print a single keyboard event as a formatted line.

        Args:
            event: The ``KeyEvent`` to display.
        """
        if (
            event.event_type == EventType.RELEASE
            and not self._config.show_release_events
        ):
            return

        c = self._c
        ts = datetime.datetime.fromtimestamp(event.wall_time).strftime(
            "%H:%M:%S.%f"
        )[:-3]  # trim to milliseconds

        if event.event_type == EventType.PRESS:
            event_label = f"{c.green}PRESS  {c.reset}"
        else:
            event_label = f"{c.magenta}RELEASE{c.reset}"

        vk_str = str(event.vk_code) if event.vk_code is not None else "—"
        scan_str = (
            f"0x{event.scan_code:02X}"
            if event.scan_code is not None
            else "—"
        )

        key_display = event.key_name

        category_str = f"{c.dim}{event.key_category}{c.reset}"

        print(
            f"  {c.gray}{ts}{c.reset}  "
            f"{event_label}  "
            f"{c.bold}{c.white}{key_display:<12}{c.reset} "
            f"{c.blue}{vk_str:<8}{c.reset}"
            f"{c.cyan}{scan_str:<8}{c.reset}"
            f"{category_str}"
        )
        sys.stdout.flush()

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------

    def render_summary(self, summary: str) -> None:
        """Print the session summary.

        Args:
            summary: Pre-formatted summary string (from
                     ``SessionStatistics.generate_summary()``).
        """
        c = self._c
        print(f"\n{c.cyan}{c.bold}{summary}{c.reset}")
        sys.stdout.flush()

    # ------------------------------------------------------------------
    # Informational Messages
    # ------------------------------------------------------------------

    def render_info(self, message: str) -> None:
        """Print a general informational message.

        Args:
            message: The text to display.
        """
        c = self._c
        print(f"  {c.dim}ℹ {message}{c.reset}")
        sys.stdout.flush()

    def render_shutdown(self) -> None:
        """Print the shutdown message."""
        c = self._c
        print()
        print(f"  {c.yellow}{c.bold}⏹  ESC pressed — stopping listener…{c.reset}")
        sys.stdout.flush()


# ======================================================================
# Internal helpers for colour toggling
# ======================================================================


class _Color:
    """Container for ANSI colour codes."""

    reset = _RESET
    bold = _BOLD
    dim = _DIM
    cyan = _CYAN
    green = _GREEN
    yellow = _YELLOW
    red = _RED
    magenta = _MAGENTA
    blue = _BLUE
    white = _WHITE
    gray = _GRAY


class _NoColor:
    """No-op colour codes (empty strings)."""

    reset = ""
    bold = ""
    dim = ""
    cyan = ""
    green = ""
    yellow = ""
    red = ""
    magenta = ""
    blue = ""
    white = ""
    gray = ""
