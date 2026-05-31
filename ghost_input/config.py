"""
config.py — Application Configuration
======================================

Centralises every tuneable parameter into a single ``AppConfig``
dataclass.  All configuration lives in memory — no config files are
read or written (a deliberate safety decision to avoid persisting any
data to disk).

Educational Note
----------------
Separating configuration from logic is a fundamental software-
engineering practice.  It makes it easy to change behaviour (e.g. the
exit key, colour mode, or how many "top keys" to show in the summary)
without touching the core event-handling code.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass


@dataclass(frozen=True)
class AppConfig:
    """Immutable application configuration.

    Attributes:
        exit_key:            Key name that terminates the application
                             (default ``'esc'``).
        log_level:           Python logging level for internal messages.
        top_keys_count:      Number of most-frequent keys to show in
                             the session summary.
        enable_colors:       Whether to use ANSI colour codes in console
                             output.
        show_release_events: Whether to display key-release events (some
                             learners may want to focus only on presses).
        save_to_file:        Whether to save the session summary report to
                             a .txt file in the main directory on exit.
    """

    exit_key: str = "esc"
    log_level: int = logging.INFO
    top_keys_count: int = 10
    enable_colors: bool = True
    show_release_events: bool = True
    save_to_file: bool = True

    @classmethod
    def default(cls) -> "AppConfig":
        """Return the default configuration."""
        return cls()
