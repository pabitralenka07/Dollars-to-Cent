"""Tests for session history tracking and JSON/CSV export."""

from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

from dollars_to_cents.converter import calculate_change, convert_dollars
from dollars_to_cents.history import ConversionHistory


class TestHistory(unittest.TestCase):
    def test_history_totals_and_exports(self) -> None:
        history = ConversionHistory()
        history.add_conversion(convert_dollars("0.58"))
        history.add_change(calculate_change("1.25", "2.00"))

        self.assertEqual(len(history), 2)
        self.assertEqual(history.total_cents_converted, 133)
        self.assertEqual(history.total_coins_dispensed, 9)
        self.assertEqual(history.coin_totals()["quarters"], 5)

        with tempfile.TemporaryDirectory() as tmp:
            json_path = Path(tmp) / "history.json"
            csv_path = Path(tmp) / "history.csv"
            history.export_json(json_path)
            history.export_csv(csv_path)

            payload = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(payload["count"], 2)
            self.assertEqual(payload["total_cents"], 133)
            self.assertEqual(len(payload["entries"]), 2)

            with csv_path.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["total_cents"], "58")
            self.assertEqual(rows[1]["mode"], "change")
            self.assertEqual(rows[1]["price_dollars"], "1.25")


if __name__ == "__main__":
    unittest.main()
