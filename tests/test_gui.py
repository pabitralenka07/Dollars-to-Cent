"""Tests for the pure-Python Tkinter GUI."""

from __future__ import annotations

import tkinter as tk
import unittest

from dollars_to_cents.converter import DIME, NICKEL, PENNY, QUARTER
from dollars_to_cents.gui import DollarsToCentsApp


class TestGuiApp(unittest.TestCase):
    def setUp(self) -> None:
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk display unavailable: {exc}")
        self.root.withdraw()
        self.app = DollarsToCentsApp(self.root)

    def tearDown(self) -> None:
        if hasattr(self, "root"):
            self.root.destroy()

    def test_convert_amount_updates_panel_and_history(self) -> None:
        self.app.convert_amount_var.set("$0.58")
        result = self.app.convert_amount()
        self.assertIsNotNone(result)
        assert result is not None
        self.assertEqual(result.total_cents, 58)
        self.assertEqual(dict(result.coins), {QUARTER: 2, DIME: 0, NICKEL: 1, PENNY: 3})
        self.assertEqual(self.app.convert_panel._cents_var.get(), "58 cents")
        self.assertEqual(self.app.convert_panel._coins_var.get(), "6 coins")
        self.assertEqual(len(self.app.history), 1)
        self.assertEqual(len(self.app.history_tree.get_children()), 1)

    def test_invalid_amount_sets_error_message(self) -> None:
        self.app.convert_amount_var.set("-5.00")
        result = self.app.convert_amount()
        self.assertIsNone(result)
        self.assertIn("cannot be negative", self.app.convert_error_var.get())

    def test_extended_and_till_options(self) -> None:
        self.app.extended_var.set(True)
        self.app._on_options_changed()
        self.app.convert_amount_var.set("1.91")
        result = self.app.convert_amount()
        self.assertIsNotNone(result)
        assert result is not None
        self.assertEqual(result.total_coins, 6)

        # Now limit quarters to 0 in standard mode
        self.app.extended_var.set(False)
        self.app.till_enabled_var.set(True)
        self.app._toggle_till_row()
        self.app.till_vars[QUARTER].set("0")
        self.app.till_vars[DIME].set("10")
        self.app.convert_amount_var.set("0.50")
        till_result = self.app.convert_amount()
        self.assertIsNotNone(till_result)
        assert till_result is not None
        self.assertEqual(dict(till_result.coins)[QUARTER], 0)
        self.assertEqual(dict(till_result.coins)[DIME], 5)

    def test_change_calculator_and_clear_history(self) -> None:
        self.app.price_var.set("3.42")
        self.app.tendered_var.set("5.00")
        self.app.calculate_change_action()
        self.assertEqual(self.app.change_error_var.get(), "")
        self.assertEqual(self.app.change_panel._dollars_var.get(), "$1.58")
        self.assertEqual(self.app.change_panel._cents_var.get(), "158 cents")
        self.assertEqual(len(self.app.history), 1)

        self.app.clear_history()
        self.assertEqual(len(self.app.history), 0)
        self.assertEqual(len(self.app.history_tree.get_children()), 0)


if __name__ == "__main__":
    unittest.main()
