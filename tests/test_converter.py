"""Unit tests for core dollar-to-cent and coin conversion logic."""

from __future__ import annotations

import unittest
from decimal import Decimal

from dollars_to_cents.converter import (
    DIME,
    DOLLAR_COIN,
    EXTENDED_COINS,
    HALF_DOLLAR,
    NICKEL,
    PENNY,
    QUARTER,
    STANDARD_COINS,
    CoinType,
    ConversionError,
    InsufficientCoinsError,
    InsufficientTenderError,
    calculate_change,
    cents_to_coins,
    cents_to_coins_with_inventory,
    convert_dollars,
    dollars_to_cents,
)


class TestDollarsToCents(unittest.TestCase):
    def test_prompt_examples(self) -> None:
        res_275 = convert_dollars("$2.75")
        self.assertEqual(res_275.dollars, Decimal("2.75"))
        self.assertEqual(res_275.total_cents, 275)
        self.assertEqual(
            dict(res_275.coins),
            {QUARTER: 11, DIME: 0, NICKEL: 0, PENNY: 0},
        )
        self.assertEqual(res_275.total_coins, 11)

        res_058 = convert_dollars("$0.58")
        self.assertEqual(res_058.total_cents, 58)
        self.assertEqual(
            dict(res_058.coins),
            {QUARTER: 2, DIME: 0, NICKEL: 1, PENNY: 3},
        )
        self.assertEqual(res_058.total_coins, 6)

    def test_floating_point_precision_traps(self) -> None:
        for raw, expected_cents in [
            (0.29, 29),
            (0.57, 57),
            (19.99, 1999),
            ("0.01", 1),
            (".5", 50),
            ("5", 500),
            ("$1,234.56", 123456),
            ("2.750", 275),
            ("0.00", 0),
        ]:
            with self.subTest(raw=raw):
                _, cents = dollars_to_cents(raw)
                self.assertEqual(cents, expected_cents)

    def test_sub_cent_precision_rejected_unless_rounding_enabled(self) -> None:
        with self.assertRaises(ConversionError):
            dollars_to_cents("1.005")

        dec, cents = dollars_to_cents("1.005", round_half_cents=True)
        self.assertEqual(dec, Decimal("1.01"))
        self.assertEqual(cents, 101)

    def test_invalid_inputs_raise_conversion_error(self) -> None:
        for bad in ["", "   ", "$", "-1.00", "-$0.01", "abc", "NaN", "inf", "1_00", True]:
            with self.subTest(bad=bad):
                with self.assertRaises(ConversionError):
                    dollars_to_cents(bad)  # type: ignore[arg-type]

    def test_extended_coins(self) -> None:
        res = convert_dollars("1.91", denominations=EXTENDED_COINS)
        self.assertEqual(res.total_cents, 191)
        self.assertEqual(
            dict(res.coins),
            {
                DOLLAR_COIN: 1,
                HALF_DOLLAR: 1,
                QUARTER: 1,
                DIME: 1,
                NICKEL: 1,
                PENNY: 1,
            },
        )
        self.assertEqual(res.total_coins, 6)

    def test_zero_dollars(self) -> None:
        res = convert_dollars("0")
        self.assertEqual(res.total_cents, 0)
        self.assertEqual(res.total_coins, 0)
        self.assertEqual(res.non_zero_coins, [])


class TestBoundedInventoryAndChange(unittest.TestCase):
    def test_inventory_falls_back_when_quarters_exhausted(self) -> None:
        inventory = {QUARTER: 1, DIME: 10, NICKEL: 10, PENNY: 10}
        coins = dict(cents_to_coins_with_inventory(65, inventory, STANDARD_COINS))
        self.assertEqual(coins, {QUARTER: 1, DIME: 4, NICKEL: 0, PENNY: 0})

    def test_inventory_avoids_greedy_dead_end(self) -> None:
        # Greedy picks 1 quarter and gets stuck with 5 cents remaining; DP picks 3 dimes.
        inventory = {QUARTER: 1, DIME: 3, NICKEL: 0, PENNY: 0}
        coins = dict(cents_to_coins_with_inventory(30, inventory, STANDARD_COINS))
        self.assertEqual(coins, {QUARTER: 0, DIME: 3, NICKEL: 0, PENNY: 0})

    def test_inventory_never_reuses_single_bundle(self) -> None:
        two_cent = CoinType("two-cent", "two-cents", 2, "2¢")
        one_cent = PENNY
        coins = dict(
            cents_to_coins_with_inventory(
                5,
                {two_cent: 1, one_cent: 5},
                (two_cent, one_cent),
            )
        )
        self.assertEqual(coins, {two_cent: 1, one_cent: 3})

    def test_insufficient_inventory_raises(self) -> None:
        inventory = {QUARTER: 1, DIME: 0, NICKEL: 0, PENNY: 3}
        with self.assertRaises(InsufficientCoinsError):
            cents_to_coins_with_inventory(29, inventory, STANDARD_COINS)

    def test_calculate_change(self) -> None:
        change = calculate_change("3.42", "5.00")
        self.assertEqual(change.change_dollars, Decimal("1.58"))
        self.assertEqual(change.breakdown.total_cents, 158)
        self.assertEqual(
            dict(change.breakdown.coins),
            {QUARTER: 6, DIME: 0, NICKEL: 1, PENNY: 3},
        )

    def test_insufficient_tender_raises(self) -> None:
        with self.assertRaises(InsufficientTenderError):
            calculate_change("5.00", "4.99")

    def test_cents_to_coins_validation(self) -> None:
        with self.assertRaises(ConversionError):
            cents_to_coins(-1)
        with self.assertRaises(ConversionError):
            cents_to_coins(10, denominations=())


if __name__ == "__main__":
    unittest.main()
