"""
statistics.py — Session Statistics Aggregation
===============================================

Collects aggregate statistics about keyboard events during a session:

* Total key presses and releases.
* Per-key frequency counts (using ``collections.Counter``).
* Keys-per-minute typing rate.
* Session duration.

**Safety:** Only *key names* are counted — never sequences.  There is
no way to reconstruct what the user typed from the data stored here.

Educational Note
----------------
``collections.Counter`` is a specialised ``dict`` subclass designed
for counting hashable objects.  It provides handy methods like
``most_common(n)`` which returns the *n* highest-frequency items in
descending order — perfect for "top keys" leaderboards.
"""

from __future__ import annotations

import datetime
import time
from collections import Counter
from typing import List, Tuple

from .models import EventType, KeyEvent


class SessionStatistics:
    """Accumulates aggregate keyboard-event statistics.

    This class is designed to be **append-only** during a session: you
    feed it ``KeyEvent`` objects one at a time, and it updates its
    internal counters.  When the session ends you call
    ``generate_summary()`` to get a human-readable report.
    """

    def __init__(self) -> None:
        self._total_presses: int = 0
        self._total_releases: int = 0
        self._key_frequency: Counter[str] = Counter()
        self._category_frequency: Counter[str] = Counter()
        self._session_start: float = time.monotonic()
        self._session_start_wall: float = time.time()
        self._history: List[KeyEvent] = []

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def record_event(self, event: KeyEvent) -> None:
        """Record a single keyboard event.

        Updates press/release totals and per-key frequency counters.

        Args:
            event: The ``KeyEvent`` to record.
        """
        # Append the event to chronological history
        self._history.append(event)

        if event.event_type == EventType.PRESS:
            self._total_presses += 1
            # Only count presses for frequency (avoids double-counting).
            self._key_frequency[event.key_name] += 1
            self._category_frequency[str(event.key_category)] += 1
        else:
            self._total_releases += 1

    @property
    def total_presses(self) -> int:
        """Total number of key-press events recorded."""
        return self._total_presses

    @property
    def total_releases(self) -> int:
        """Total number of key-release events recorded."""
        return self._total_releases

    @property
    def session_duration_seconds(self) -> float:
        """Elapsed time since the session started (seconds)."""
        return time.monotonic() - self._session_start

    @property
    def keys_per_minute(self) -> float:
        """Average key-press rate (presses per minute)."""
        elapsed_minutes = self.session_duration_seconds / 60.0
        if elapsed_minutes <= 0:
            return 0.0
        return self._total_presses / elapsed_minutes

    def most_frequent_keys(self, n: int = 10) -> List[Tuple[str, int]]:
        """Return the *n* most frequently pressed keys.

        Args:
            n: How many keys to return.

        Returns:
            A list of ``(key_name, count)`` tuples sorted by count
            descending.
        """
        return self._key_frequency.most_common(n)

    def category_breakdown(self) -> List[Tuple[str, int]]:
        """Return press counts grouped by key category.

        Returns:
            A list of ``(category_name, count)`` tuples sorted by
            count descending.
        """
        return self._category_frequency.most_common()

    # ------------------------------------------------------------------
    # Summary Generation
    # ------------------------------------------------------------------

    def generate_summary(self) -> str:
        """Produce a formatted, multi-line session summary.

        Returns:
            A human-readable string suitable for printing to the
            console.
        """
        duration = self.session_duration_seconds
        minutes = int(duration // 60)
        seconds = int(duration % 60)

        lines: list[str] = []
        lines.append("")
        lines.append("=" * 60)
        lines.append("  SESSION SUMMARY")
        lines.append("=" * 60)
        lines.append("")
        lines.append(f"  Duration .............. {minutes}m {seconds}s")
        lines.append(f"  Total key presses ..... {self._total_presses}")
        lines.append(f"  Total key releases .... {self._total_releases}")
        lines.append(f"  Keys per minute ....... {self.keys_per_minute:.1f}")
        lines.append("")

        # -- Top keys --------------------------------------------------
        top_keys = self.most_frequent_keys()
        if top_keys:
            lines.append("  TOP KEYS:")
            max_name_len = max(len(name) for name, _ in top_keys)
            for rank, (name, count) in enumerate(top_keys, start=1):
                bar = "█" * min(count, 30)
                lines.append(
                    f"    {rank:>2}. {name:<{max_name_len}}  "
                    f"{count:>5}  {bar}"
                )
            lines.append("")

        # -- Category breakdown ----------------------------------------
        categories = self.category_breakdown()
        if categories:
            lines.append("  KEY CATEGORIES:")
            max_cat_len = max(len(cat) for cat, _ in categories)
            for cat, count in categories:
                lines.append(f"    {cat:<{max_cat_len}}  {count:>5}")
            lines.append("")

        # -- Event History ---------------------------------------------
        if self._history:
            lines.append("  CHRONOLOGICAL EVENT HISTORY:")
            lines.append(
                f"    {'TIMESTAMP':<12} {'EVENT':<9} {'KEY':<12} "
                f"{'VK':<8} {'SCAN':<8} {'CATEGORY'}"
            )
            lines.append("    " + "─" * 58)
            for ev in self._history:
                ts = datetime.datetime.fromtimestamp(ev.wall_time).strftime("%H:%M:%S.%f")[:-3]
                event_label = "PRESS" if ev.event_type == EventType.PRESS else "RELEASE"
                vk_str = str(ev.vk_code) if ev.vk_code is not None else "—"
                scan_str = f"0x{ev.scan_code:02X}" if ev.scan_code is not None else "—"
                lines.append(
                    f"    {ts:<12} {event_label:<9} {ev.key_name:<12} "
                    f"{vk_str:<8} {scan_str:<8} {ev.key_category}"
                )
            lines.append("")

        lines.append("=" * 60)
        lines.append("")
        return "\n".join(lines)
