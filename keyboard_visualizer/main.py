"""
main.py — Application Entry Point
==================================

Orchestrates startup, listener registration, and clean shutdown.

The lifecycle is:

1. Parse configuration.
2. Initialise the logger, statistics collector, console renderer,
   and event handler.
3. Print the startup banner.
4. Start the ``pynput.keyboard.Listener`` (blocking join).
5. When the listener stops (ESC pressed), print the session summary.

Educational Note
----------------
**Event loops and blocking listeners:**

``pynput.keyboard.Listener`` is a ``threading.Thread`` subclass.
Calling ``listener.join()`` blocks the main thread until the listener
stops.  This is the simplest form of an *event loop*: the OS delivers
events, our callbacks handle them, and the main thread waits.

More sophisticated applications use ``asyncio`` or GUI event loops
(``tkinter.mainloop()``, Qt's ``exec()``), but the underlying
principle is the same: *register handlers, then wait for events*.

**Graceful shutdown:**

When the user presses ESC, the ``on_press`` callback returns ``False``,
which tells ``pynput`` to stop the listener thread.  ``join()``
unblocks, and execution continues with the summary printout.  We also
register an ``atexit`` handler so that Ctrl+C (``KeyboardInterrupt``)
produces a summary too.
"""

from __future__ import annotations

import atexit
import datetime
import os
import signal
import sys

from pynput.keyboard import Listener

from .config import AppConfig
from .event_handler import KeyboardEventHandler
from .logger import setup_logging
from .statistics import SessionStatistics
from .ui_output import ConsoleRenderer


def main() -> None:
    """Run the Keyboard Event Visualizer."""

    # 1. Configuration ------------------------------------------------
    config = AppConfig.default()

    # 2. Initialise components ----------------------------------------
    log = setup_logging(level=config.log_level)
    stats = SessionStatistics()
    renderer = ConsoleRenderer(config)

    # Track whether we've already printed the summary to avoid duplicates.
    summary_printed = False

    def print_summary() -> None:
        nonlocal summary_printed
        if summary_printed:
            return
        summary_printed = True
        summary = stats.generate_summary()
        renderer.render_summary(summary)

        # Save to file
        if config.save_to_file:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"session_log_{timestamp}.txt"
            main_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            logs_dir = os.path.join(main_dir, "session_logs")
            os.makedirs(logs_dir, exist_ok=True)
            filepath = os.path.join(logs_dir, filename)
            try:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(summary)
                renderer.render_info(f"Session summary saved to: session_logs/{filename}")
            except Exception as e:
                log.error(f"Failed to save session summary to file: {e}")

    # Register atexit so Ctrl+C also produces a summary.
    atexit.register(print_summary)

    handler = KeyboardEventHandler(
        stats=stats,
        renderer=renderer,
        config=config,
    )

    # 3. Startup banner -----------------------------------------------
    renderer.render_banner()
    log.info("Keyboard Event Visualizer started.  Press ESC to exit.")

    # 4. Start listener (blocks until ESC is pressed) -----------------
    try:
        with Listener(
            on_press=handler.on_press,
            on_release=handler.on_release,
        ) as listener:
            listener.join()
    except KeyboardInterrupt:
        log.info("Interrupted by user (Ctrl+C).")
    except Exception:
        log.exception("Unexpected error in listener.")
    finally:
        # 5. Session summary ------------------------------------------
        print_summary()

    log.info("Keyboard Event Visualizer exited cleanly.")
