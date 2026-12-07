"""Session history tracking and JSON/CSV export using Python standard library."""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from .converter import ChangeResult, ConversionResult


@dataclass(frozen=True, slots=True)
class HistoryEntry:
    """Single conversion or change calculation recorded during a session."""

    timestamp: str
    mode: str
    result: ConversionResult
    price_dollars: Decimal | None = None
    tendered_dollars: Decimal | None = None

    def to_dict(self) -> dict[str, object]:
        """Serialize entry to a JSON-compatible dictionary."""
        payload: dict[str, object] = {
            "timestamp": self.timestamp,
            "mode": self.mode,
            **self.result.to_dict(),
        }
        if self.price_dollars is not None:
            payload["price_dollars"] = f"{self.price_dollars:.2f}"
        if self.tendered_dollars is not None:
            payload["tendered_dollars"] = f"{self.tendered_dollars:.2f}"
        return payload


@dataclass
class ConversionHistory:
    """In-memory history log with aggregate statistics and file export."""

    _entries: list[HistoryEntry] = field(default_factory=list)

    @property
    def entries(self) -> tuple[HistoryEntry, ...]:
        """Return an immutable snapshot of all history entries."""
        return tuple(self._entries)

    def __len__(self) -> int:
        return len(self._entries)

    def add_conversion(
        self,
        result: ConversionResult,
        *,
        mode: str = "convert",
    ) -> HistoryEntry:
        """Record a standard or till-constrained conversion result."""
        entry = HistoryEntry(
            timestamp=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            mode=mode,
            result=result,
        )
        self._entries.append(entry)
        return entry

    def add_change(self, change_result: ChangeResult) -> HistoryEntry:
        """Record a change calculation result."""
        entry = HistoryEntry(
            timestamp=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            mode="change",
            result=change_result.breakdown,
            price_dollars=change_result.price_dollars,
            tendered_dollars=change_result.tendered_dollars,
        )
        self._entries.append(entry)
        return entry

    @property
    def total_cents_converted(self) -> int:
        """Sum of cents across all recorded entries."""
        return sum(entry.result.total_cents for entry in self._entries)

    @property
    def total_coins_dispensed(self) -> int:
        """Sum of coins across all recorded entries."""
        return sum(entry.result.total_coins for entry in self._entries)

    def coin_totals(self) -> dict[str, int]:
        """Aggregate coin counts across all entries by plural coin name."""
        totals: dict[str, int] = {}
        for entry in self._entries:
            for coin, count in entry.result.coins:
                totals[coin.plural] = totals.get(coin.plural, 0) + count
        return totals

    def clear(self) -> None:
        """Remove all recorded entries."""
        self._entries.clear()

    def export_json(self, path: str | Path) -> Path:
        """Write session history and summary statistics to a JSON file."""
        target = Path(path)
        payload = {
            "count": len(self._entries),
            "total_cents": self.total_cents_converted,
            "total_dollars": f"{self.total_cents_converted / 100:.2f}",
            "total_coins": self.total_coins_dispensed,
            "coin_totals": self.coin_totals(),
            "entries": [entry.to_dict() for entry in self._entries],
        }
        target.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        return target

    def export_csv(self, path: str | Path) -> Path:
        """Write session history entries to a CSV file."""
        target = Path(path)
        coin_columns: list[str] = []
        seen: set[str] = set()
        for entry in self._entries:
            for coin, _ in entry.result.coins:
                if coin.plural not in seen:
                    seen.add(coin.plural)
                    coin_columns.append(coin.plural)

        fieldnames = [
            "timestamp",
            "mode",
            "dollars",
            "total_cents",
            "total_coins",
            "price_dollars",
            "tendered_dollars",
            *coin_columns,
        ]
        with target.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            for entry in self._entries:
                coin_map = {coin.plural: count for coin, count in entry.result.coins}
                row: dict[str, object] = {
                    "timestamp": entry.timestamp,
                    "mode": entry.mode,
                    "dollars": f"{entry.result.dollars:.2f}",
                    "total_cents": entry.result.total_cents,
                    "total_coins": entry.result.total_coins,
                    "price_dollars": (
                        f"{entry.price_dollars:.2f}"
                        if entry.price_dollars is not None
                        else ""
                    ),
                    "tendered_dollars": (
                        f"{entry.tendered_dollars:.2f}"
                        if entry.tendered_dollars is not None
                        else ""
                    ),
                }
                for col in coin_columns:
                    row[col] = coin_map.get(col, 0)
                writer.writerow(row)
        return target
