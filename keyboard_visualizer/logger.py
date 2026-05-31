"""
logger.py — Application-Level Logging
======================================

Sets up Python's built-in ``logging`` module for the application.
Logs go **only** to the console (``stderr``) — never to a file.  This
is an intentional safety constraint: we must not persist any data that
could be correlated with user keystrokes.

The logger is used for *application-level* messages (startup, shutdown,
errors), **not** for recording keyboard events.  Event display is
handled separately by ``ui_output.py``.

Educational Note
----------------
Python's ``logging`` module follows a publisher–subscriber pattern:

1. **Loggers** create ``LogRecord`` objects.
2. **Handlers** decide where each record goes (console, file, network).
3. **Formatters** control what each line looks like.

Using ``logging`` instead of bare ``print()`` statements lets you
filter messages by severity, add timestamps automatically, and
redirect output without changing application code.
"""

from __future__ import annotations

import logging
import sys


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure and return the application logger.

    Args:
        level: Minimum severity level to display (default ``INFO``).

    Returns:
        A ``logging.Logger`` instance named ``keyboard_visualizer``.
    """
    logger = logging.getLogger("keyboard_visualizer")
    logger.setLevel(level)

    # Avoid adding duplicate handlers if called more than once.
    if not logger.handlers:
        console_handler = logging.StreamHandler(sys.stderr)
        console_handler.setLevel(level)

        formatter = logging.Formatter(
            fmt="%(asctime)s [%(levelname)-8s] %(name)s: %(message)s",
            datefmt="%H:%M:%S",
        )
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    return logger
