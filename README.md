<div align="center">

# 🚀 Dollars to Cents

**A pure-Python Tkinter desktop app that converts dollar amounts into exact integer cents and the fewest possible US coins — zero external frameworks required.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![GUI](https://img.shields.io/badge/GUI-Tkinter%20(Stdlib)-0F766E)](#%EF%B8%8F-tech-stack)
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero-16A34A)](#%EF%B8%8F-getting-started)
[![Tests](https://img.shields.io/badge/Tests-18%20Passing-22C55E)](#-testing)
[![License](https://img.shields.io/badge/License-TODO-lightgrey)](#-license)
<!-- TODO: Replace License badge with your chosen license (e.g., MIT) and add a GitHub Actions CI badge if you set up workflows -->

</div>

---

## 📑 Table of Contents

- [📖 About the Project](#-about-the-project)
- [✨ Features](#-features)
- [🛠️ Tech Stack](#️-tech-stack)
- [📸 Screenshots / Demo](#-screenshots--demo)
- [📂 Project Structure](#-project-structure)
- [⚙️ Getting Started](#️-getting-started)
- [🧪 Testing](#-testing)
- [📡 Usage / API Reference](#-usage--api-reference)
- [🗺️ Roadmap](#️-roadmap)
- [🤝 Contributing](#-contributing)
- [📄 License](#-license)
- [👤 Author / Contact & Acknowledgments](#-author--contact--acknowledgments)

---

## 📖 About the Project

**Dollars to Cents** turns a user-entered dollar amount (like `$2.75` or `0.58`) into exact integer cents and calculates the minimum number of coins needed to represent that value.

Many beginner currency converters multiply floating-point numbers directly (`0.29 * 100`), which can trigger IEEE-754 precision bugs (`28.999999999999996`). This project solves that using Python's built-in `decimal.Decimal` arithmetic, and pairs it with a clean **Tkinter** desktop interface, a **Change Calculator**, a **bounded coin-drawer (till) solver**, and **JSON/CSV session exports** — all built strictly with the Python standard library.

---

## ✨ Features

- 🎯 **Exact Currency Math**: Uses `decimal.Decimal` with `ROUND_HALF_UP` to avoid binary floating-point rounding bugs.
- 🪙 **Minimum Coin Breakdown**: Breaks cents down across quarters (`25¢`), dimes (`10¢`), nickels (`5¢`), and pennies (`1¢`) with custom `Canvas`-drawn metallic coin badges.
- 💵 **Extended Coin Mode**: Optional toggle to include dollar coins (`$1`) and half dollars (`50¢`).
- 🧮 **Limited Coin Drawer (Till) Solver**: Uses bounded knapsack dynamic programming with binary splitting to find the optimal coin combination even when specific denominations are limited or out of stock.
- 🧾 **Change Calculator**: Enter an item price and amount tendered to compute change due in dollars, cents, and coins.
- ⚡ **Quick Presets & Flexible Input**: Accepts formats like `$0.58`, `2.75`, `$1,234.56`, `.5`, and `5`, plus one-click sample buttons and clipboard summary copy.
- 📊 **Session History & Export**: Tracks every conversion and change calculation in a sortable table and exports results to `.json` or `.csv`.
- 🧱 **Zero Frameworks**: Runs purely on the Python standard library with no `pip install` steps.

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend (Desktop GUI)** | `tkinter` & `tkinter.ttk` | Tabbed desktop interface, `Canvas` coin graphics, spinboxes, `Treeview` history, file dialogs |
| **Backend (Core Engine)** | Python 3.10+ (`decimal`, `dataclasses`) | Currency parsing, greedy & bounded-DP coin solvers, change calculation, history & JSON/CSV export |
| **Tools & Testing** | `unittest`, `git` | Automated test suite (18 tests) covering converter math, history exports, and GUI behavior |

---

## 📸 Screenshots / Demo

<div align="center">

![Dollars to Cents — Convert Dollars Tab](docs/screenshots/convert-tab.jpg)

*Convert Dollars tab showing quick presets, KPI summary cards, and Canvas-drawn coin badges.*

</div>

> **TODO (Optional):** Add screenshots of the **Change Calculator** and **History & Export** tabs to `docs/screenshots/` if you want a full multi-tab gallery.

---

## 📂 Project Structure

```text
Dollars-to-Cent/
├── main.py                        # Top-level entry point that launches the GUI
├── README.md                      # Project documentation
├── docs/                          # Documentation assets
│   └── screenshots/
│       └── convert-tab.jpg        # GUI screenshot used in README
├── dollars_to_cents/              # Core application package
│   ├── __init__.py                # Public library exports
│   ├── __main__.py                # Enables `python3 -m dollars_to_cents`
│   ├── converter.py               # Decimal parsing, greedy & DP coin solvers, change logic
│   ├── gui.py                     # Tkinter desktop interface and coin visualization widgets
│   └── history.py                 # In-memory session history and JSON/CSV exporters
└── tests/                         # Standard-library unittest suite
    ├── test_converter.py          # Unit tests for parsing, coin math, DP till, and change calc
    ├── test_gui.py                # Unit tests for Tkinter GUI state and interactions
    └── test_history.py            # Unit tests for session totals and JSON/CSV export
```

---

## ⚙️ Getting Started

### ✅ Prerequisites

- **Python 3.10 or higher** (verified on Python `3.14.3`)
- **Tkinter** (bundled with standard Python installers on macOS and Windows; on some Linux distros, install `python3-tk` via your package manager)
- **Git** (optional, for cloning)

### 📥 Installation

No third-party packages or virtual environments are required. Clone the repository and enter the project folder:

```bash
git clone https://github.com/pabitralenka07/Dollars-to-Cent.git
cd Dollars-to-Cent
```

*(No environment variables are needed — the app runs completely locally.)*

### ▶️ Running the Project

Launch the desktop GUI using either command from the project root:

```bash
python3 main.py
```

or as a Python module:

```bash
python3 -m dollars_to_cents
```

---

## 🧪 Testing

The project includes **18 unit tests** written with Python's built-in `unittest` module. Run the full test suite from the project root:

```bash
python3 -m unittest discover -s tests -v
```

<details>
<summary>What the test suite covers</summary>

- **Converter & Edge Cases (`tests/test_converter.py`)**: Prompt examples (`$2.75`, `$0.58`), floating-point traps (`0.29`, `0.57`, `19.99`), sub-cent precision rejection/rounding, invalid inputs, extended denominations, bounded till DP edge cases, and change calculation errors.
- **GUI Behavior (`tests/test_gui.py`)**: Dollar conversion updates, error handling, extended-coin & limited-till toggles, change calculation, and clearing session history.
- **History & Exports (`tests/test_history.py`)**: Cumulative cent/coin totals and JSON/CSV file output verification.

</details>

---

## 📡 Usage / API Reference

In addition to the desktop GUI, you can import `dollars_to_cents` directly in your own Python scripts:

```python
from dollars_to_cents import (
    EXTENDED_COINS,
    calculate_change,
    convert_dollars,
)
from dollars_to_cents.converter import DIME, NICKEL, PENNY, QUARTER

# 1. Standard 4-coin conversion
res = convert_dollars("$0.58")
print(res.total_cents)   # 58
print(res.total_coins)   # 6
print(res.to_dict())     # {'input': '$0.58', 'dollars': '0.58', 'total_cents': 58, ...}

# 2. Extended coins ($1 and 50¢ included)
ext = convert_dollars("1.91", denominations=EXTENDED_COINS)

# 3. Limited coin drawer (e.g., out of quarters)
till = {QUARTER: 0, DIME: 10, NICKEL: 10, PENNY: 10}
limited = convert_dollars("0.50", inventory=till)

# 4. Change calculation
change = calculate_change("3.42", "5.00")
print(change.change_dollars)  # Decimal('1.58')
```

<details>
<summary>Public API Reference Table</summary>

| Symbol | Type | Description |
| :--- | :--- | :--- |
| `parse_dollar_amount(raw, *, round_half_cents=False)` | Function | Parses `str \| int \| float \| Decimal` into a non-negative 2-decimal `Decimal`. |
| `dollars_to_cents(amount, *, round_half_cents=False)` | Function | Returns `(Decimal dollars, int total_cents)`. |
| `cents_to_coins(total_cents, denominations=STANDARD_COINS)` | Function | Greedy minimum-coin breakdown for canonical US coins. |
| `cents_to_coins_with_inventory(total_cents, inventory, denominations=STANDARD_COINS)` | Function | Bounded knapsack DP solver respecting available coin counts (up to `$2,000.00`). |
| `convert_dollars(raw, *, denominations=STANDARD_COINS, round_half_cents=False, inventory=None)` | Function | End-to-end conversion returning a `ConversionResult`. |
| `calculate_change(price, tendered, *, denominations=STANDARD_COINS, round_half_cents=False, inventory=None)` | Function | Computes change due and coin breakdown as a `ChangeResult`. |
| `ConversionHistory` | Class | Records entries (`add_conversion`, `add_change`), computes totals, and exports JSON/CSV (`export_json`, `export_csv`). |
| `ConversionError` / `InsufficientTenderError` / `InsufficientCoinsError` | Exceptions | Validation and solver errors raised on bad input, short payment, or impossible till change. |

</details>

---

## 🗺️ Roadmap

- [ ] Add dark/light theme toggle in the Tkinter UI
- [ ] Support additional currencies (EUR, GBP, CAD, INR)
- [ ] Persist till inventory counts between sessions
- [ ] Package standalone executables (e.g., macOS `.app` / Windows `.exe`)
- [ ] Add GitHub Actions workflow to run `unittest` on push

---

## 🤝 Contributing

Contributions are welcome! To contribute:

1. **Fork** the repository
2. **Create** a feature branch:
   ```bash
   git checkout -b feat/your-feature-name
   ```
3. **Commit** your changes with a clear message:
   ```bash
   git commit -m "Add your feature description"
   ```
4. **Push** to your branch and open a **Pull Request**:
   ```bash
   git push origin feat/your-feature-name
   ```

Please run `python3 -m unittest discover -s tests -v` before opening a PR.

---

## 📄 License

> **TODO:** Choose a license (e.g., [MIT](https://choosealicense.com/licenses/mit/)) and add a `LICENSE` file to the project root, then update this section and the license badge at the top.

---

## 👤 Author / Contact & Acknowledgments

- **Author:** Pabitra Lenka (`@pabitralenka07`) — [GitHub Profile](https://github.com/pabitralenka07)
- **Contact:** *TODO: Add your preferred email or social links (e.g., LinkedIn / X)*
- **Acknowledgments:** Inspired by the beginner **Dollars To Cents** programming challenge and built to demonstrate clean, framework-free Python architecture.
