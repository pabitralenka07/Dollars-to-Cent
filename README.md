# Dollars to Cents (Pure Python GUI)

A zero-dependency, pure-Python standard library **Dollars to Cents** desktop application built with `tkinter` — converting dollar amounts into exact integer cents and the fewest possible US coins.

## Features

- **Tkinter Desktop GUI**:
  - **Convert Dollars tab**: Instant conversion with quick example buttons (`$0.58`, `$2.75`, `$1.91`, `$19.99`, `$125.43`), KPI cards (Dollar Value, Total Cents, Minimum Coins), `Canvas`-drawn coin badges with counts and subtotals, and **Copy Summary** to clipboard.
  - **Change Calculator tab**: Compute change due and optimal coin breakdown from item price and amount tendered.
  - **History & Export tab**: View session conversions/change calculations, cumulative totals, and export to JSON or CSV.
- **Exact `Decimal` currency math**: Avoids IEEE-754 floating-point precision bugs (such as `0.29 * 100 = 28.999999999999996`) using `decimal.Decimal` with `ROUND_HALF_UP`.
- **Flexible input parsing**: Accepts `2.75`, `$2.75`, `$1,234.56`, `.5`, `5`, and validates against negative, non-finite, or >2-decimal inputs (with an optional **Round >2 decimal places** toggle).
- **Minimum coin breakdown**:
  - **Standard 4-coin mode** (default): Quarter (`25¢`), Dime (`10¢`), Nickel (`5¢`), Penny (`1¢`).
  - **Extended 6-coin mode**: Optional toggle adding Dollar Coin (`$1`) and Half Dollar (`50¢`).
- **Bounded Till / Inventory Solver**: Optional **Limit Coin Drawer (Till)** toggle with per-coin count spinboxes using bounded knapsack dynamic programming to find the true minimum coin breakdown when coins are limited.
- **No external frameworks or packages**: Built 100% with the Python standard library (`tkinter`, `decimal`, `dataclasses`, `json`, `csv`, `unittest`).

## Project Structure

```text
.
├── main.py                        # Launches the Tkinter GUI
├── dollars_to_cents/
│   ├── __init__.py                # Public library exports
│   ├── __main__.py                # `python3 -m dollars_to_cents` GUI entry point
│   ├── converter.py               # Decimal parsing, greedy & DP coin solvers, change calc
│   ├── history.py                 # Session history & JSON/CSV export
│   └── gui.py                     # Pure-stdlib Tkinter desktop GUI
└── tests/
    ├── test_converter.py          # Core conversion, edge cases, DP till, and change tests
    ├── test_history.py            # Session history & JSON/CSV export tests
    └── test_gui.py                # Tkinter GUI tests
```

## Running the App

```bash
python3 main.py
# or
python3 -m dollars_to_cents
```

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```
