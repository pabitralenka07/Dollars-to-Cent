"""Pure-Python Tkinter GUI for Dollars to Cents (zero external frameworks)."""

from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .converter import (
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
    ConversionResult,
    calculate_change,
    convert_dollars,
)
from .history import ConversionHistory

_COIN_COLORS: dict[int, tuple[str, str]] = {
    100: ("#D4A017", "#3A2800"),  # Dollar coin - gold
    50: ("#CBD5E1", "#1E293B"),   # Half dollar - bright silver
    25: ("#B8C4D0", "#1E293B"),   # Quarter - silver
    10: ("#C5CFD9", "#1E293B"),   # Dime - silver
    5: ("#94A3B8", "#0F172A"),    # Nickel - muted nickel
    1: ("#C87544", "#2F1507"),    # Penny - copper
}


class CoinBreakdownPanel(ttk.Frame):
    """Reusable widget displaying summary KPIs and a visual coin breakdown."""

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master)
        self.columnconfigure(0, weight=1)

        # KPI cards row
        kpi_frame = ttk.Frame(self)
        kpi_frame.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        for col in range(3):
            kpi_frame.columnconfigure(col, weight=1)

        self._dollars_var = tk.StringVar(value="$0.00")
        self._cents_var = tk.StringVar(value="0 cents")
        self._coins_var = tk.StringVar(value="0 coins")
        self._summary_var = tk.StringVar(value="Enter a dollar amount to convert.")

        self._build_kpi_card(kpi_frame, 0, "DOLLAR VALUE", self._dollars_var, "#0F766E")
        self._build_kpi_card(kpi_frame, 1, "TOTAL CENTS", self._cents_var, "#1D4ED8")
        self._build_kpi_card(kpi_frame, 2, "MINIMUM COINS", self._coins_var, "#7C3AED")

        # Coin cards grid container
        self._cards_frame = ttk.Frame(self)
        self._cards_frame.grid(row=1, column=0, sticky="ew")

        # Bottom summary line + copy button
        footer = ttk.Frame(self)
        footer.grid(row=2, column=0, sticky="ew", pady=(12, 0))
        footer.columnconfigure(0, weight=1)

        self._summary_label = ttk.Label(
            footer,
            textvariable=self._summary_var,
            font=("TkDefaultFont", 11, "bold"),
            wraplength=540,
        )
        self._summary_label.grid(row=0, column=0, sticky="w")

        self._copy_btn = ttk.Button(
            footer,
            text="Copy Summary",
            command=self._copy_summary,
            state="disabled",
        )
        self._copy_btn.grid(row=0, column=1, sticky="e", padx=(8, 0))

        self.show_empty()

    def _build_kpi_card(
        self,
        parent: ttk.Frame,
        column: int,
        title: str,
        value_var: tk.StringVar,
        accent: str,
    ) -> None:
        pad = (0, 8) if column < 2 else (0, 0)
        card = tk.Frame(
            parent,
            bg="#F8FAFC",
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        card.grid(row=0, column=column, sticky="ew", padx=pad)

        tk.Label(
            card,
            text=title,
            bg="#F8FAFC",
            fg="#64748B",
            font=("TkDefaultFont", 9, "bold"),
        ).pack(anchor="w")
        tk.Label(
            card,
            textvariable=value_var,
            bg="#F8FAFC",
            fg=accent,
            font=("TkDefaultFont", 17, "bold"),
        ).pack(anchor="w", pady=(2, 0))

    def show_empty(self, denominations: tuple[CoinType, ...] = STANDARD_COINS) -> None:
        """Render an empty breakdown state for the active denominations."""
        self._dollars_var.set("$0.00")
        self._cents_var.set("0 cents")
        self._coins_var.set("0 coins")
        self._summary_var.set("Enter a dollar amount to see the coin breakdown.")
        self._copy_btn.configure(state="disabled")
        self._render_coin_cards(tuple((coin, 0) for coin in denominations))

    def display_result(self, result: ConversionResult) -> None:
        """Update KPIs and coin cards from a ConversionResult."""
        cent_word = "cent" if result.total_cents == 1 else "cents"
        coin_word = "coin" if result.total_coins == 1 else "coins"

        self._dollars_var.set(f"${result.dollars:,.2f}")
        self._cents_var.set(f"{result.total_cents:,} {cent_word}")
        self._coins_var.set(f"{result.total_coins:,} {coin_word}")

        phrase = ", ".join(f"{count} {coin.label(count)}" for coin, count in result.coins)
        self._summary_var.set(
            f"${result.dollars:,.2f} = {result.total_cents:,} {cent_word} -> {phrase}"
        )
        self._copy_btn.configure(state="normal")
        self._render_coin_cards(result.coins)

    def _render_coin_cards(self, coins: tuple[tuple[CoinType, int], ...]) -> None:
        for child in self._cards_frame.winfo_children():
            child.destroy()

        cols = 3 if len(coins) > 4 else 4
        for c in range(cols):
            self._cards_frame.columnconfigure(c, weight=1)

        for idx, (coin, count) in enumerate(coins):
            row_idx, col_idx = divmod(idx, cols)
            active = count > 0
            bg = "#FFFFFF" if active else "#F1F5F9"
            border = "#0F766E" if active else "#CBD5E1"
            fg_main = "#0F172A" if active else "#94A3B8"
            fg_sub = "#475569" if active else "#94A3B8"

            card = tk.Frame(
                self._cards_frame,
                bg=bg,
                highlightbackground=border,
                highlightthickness=2 if active else 1,
                padx=10,
                pady=10,
            )
            card.grid(row=row_idx, column=col_idx, sticky="nsew", padx=4, pady=4)

            # Metallic coin badge drawn on Canvas
            fill, text_color = _COIN_COLORS.get(
                coin.value_cents, ("#CBD5E1", "#0F172A")
            )
            if not active:
                fill = "#E2E8F0"
                text_color = "#94A3B8"

            canvas = tk.Canvas(
                card, width=52, height=52, bg=bg, highlightthickness=0
            )
            canvas.pack()
            canvas.create_oval(4, 4, 48, 48, fill=fill, outline="#64748B", width=1.5)
            canvas.create_text(
                26,
                26,
                text=coin.symbol,
                fill=text_color,
                font=("TkDefaultFont", 11, "bold"),
            )

            tk.Label(
                card,
                text=coin.plural.title(),
                bg=bg,
                fg=fg_main,
                font=("TkDefaultFont", 11, "bold"),
            ).pack(pady=(6, 0))

            tk.Label(
                card,
                text=f"× {count}",
                bg=bg,
                fg="#0F766E" if active else "#94A3B8",
                font=("TkDefaultFont", 16, "bold"),
            ).pack(pady=(2, 0))

            subtotal = (count * coin.value_cents) / 100
            tk.Label(
                card,
                text=f"${subtotal:,.2f}",
                bg=bg,
                fg=fg_sub,
                font=("TkDefaultFont", 10),
            ).pack()

    def _copy_summary(self) -> None:
        root = self.winfo_toplevel()
        root.clipboard_clear()
        root.clipboard_append(self._summary_var.get())


class DollarsToCentsApp:
    """Main Tkinter application window for Dollars to Cents."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Dollars to Cents — Pure Python")
        self.root.minsize(700, 560)
        self.history = ConversionHistory()

        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        # Shared option variables
        self.extended_var = tk.BooleanVar(value=False)
        self.round_var = tk.BooleanVar(value=False)
        self.till_enabled_var = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar(value="Ready.")

        self.till_vars: dict[CoinType, tk.StringVar] = {
            DOLLAR_COIN: tk.StringVar(value="5"),
            HALF_DOLLAR: tk.StringVar(value="5"),
            QUARTER: tk.StringVar(value="10"),
            DIME: tk.StringVar(value="10"),
            NICKEL: tk.StringVar(value="10"),
            PENNY: tk.StringVar(value="25"),
        }

        self._build_layout()

    @property
    def active_denominations(self) -> tuple[CoinType, ...]:
        return EXTENDED_COINS if self.extended_var.get() else STANDARD_COINS

    def _get_inventory(self) -> dict[CoinType, int] | None:
        if not self.till_enabled_var.get():
            return None
        inventory: dict[CoinType, int] = {}
        for coin in self.active_denominations:
            raw = self.till_vars[coin].get().strip()
            try:
                val = int(raw)
            except ValueError as exc:
                raise ConversionError(
                    f"Till count for {coin.plural} must be a whole number, got {raw!r}."
                ) from exc
            if val < 0:
                raise ConversionError(
                    f"Till count for {coin.plural} cannot be negative."
                )
            inventory[coin] = val
        return inventory

    def _build_layout(self) -> None:
        outer = ttk.Frame(self.root, padding=14)
        outer.pack(fill="both", expand=True)
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(2, weight=1)

        # Header
        header = ttk.Frame(outer)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        ttk.Label(
            header,
            text="Dollars to Cents",
            font=("TkDefaultFont", 18, "bold"),
        ).pack(side="left")
        ttk.Label(
            header,
            text="Exact Decimal math & minimum coin breakdown",
            foreground="#64748B",
        ).pack(side="left", padx=(12, 0), pady=(4, 0))

        # Shared options bar
        options_frame = ttk.LabelFrame(outer, text="Options", padding=(10, 6))
        options_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        options_frame.columnconfigure(0, weight=1)

        checks_row = ttk.Frame(options_frame)
        checks_row.grid(row=0, column=0, sticky="ew")

        ttk.Checkbutton(
            checks_row,
            text="Extended Coins ($1 & 50¢)",
            variable=self.extended_var,
            command=self._on_options_changed,
        ).pack(side="left", padx=(0, 16))
        ttk.Checkbutton(
            checks_row,
            text="Round >2 decimal places",
            variable=self.round_var,
        ).pack(side="left", padx=(0, 16))
        ttk.Checkbutton(
            checks_row,
            text="Limit Coin Drawer (Till)",
            variable=self.till_enabled_var,
            command=self._toggle_till_row,
        ).pack(side="left")

        self._till_row = ttk.Frame(options_frame)
        self._rebuild_till_inputs()

        # Notebook tabs
        self.notebook = ttk.Notebook(outer)
        self.notebook.grid(row=2, column=0, sticky="nsew")

        self._build_convert_tab()
        self._build_change_tab()
        self._build_history_tab()

        # Status bar
        status_bar = ttk.Label(
            outer,
            textvariable=self.status_var,
            foreground="#475569",
            padding=(2, 8, 2, 0),
        )
        status_bar.grid(row=3, column=0, sticky="ew")

    def _rebuild_till_inputs(self) -> None:
        for child in self._till_row.winfo_children():
            child.destroy()

        ttk.Label(self._till_row, text="Available:").pack(side="left", padx=(0, 8))
        for coin in self.active_denominations:
            ttk.Label(self._till_row, text=f"{coin.symbol}:").pack(side="left")
            spin = ttk.Spinbox(
                self._till_row,
                from_=0,
                to=9999,
                width=5,
                textvariable=self.till_vars[coin],
            )
            spin.pack(side="left", padx=(2, 10))

    def _toggle_till_row(self) -> None:
        if self.till_enabled_var.get():
            self._rebuild_till_inputs()
            self._till_row.grid(row=1, column=0, sticky="ew", pady=(8, 2))
        else:
            self._till_row.grid_forget()

    def _on_options_changed(self) -> None:
        if self.till_enabled_var.get():
            self._rebuild_till_inputs()
        if not self.convert_amount_var.get().strip():
            self.convert_panel.show_empty(self.active_denominations)

    def _build_convert_tab(self) -> None:
        tab = ttk.Frame(self.notebook, padding=14)
        tab.columnconfigure(0, weight=1)
        self.notebook.add(tab, text="  Convert Dollars  ")

        input_row = ttk.Frame(tab)
        input_row.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        input_row.columnconfigure(1, weight=1)

        ttk.Label(
            input_row,
            text="Dollar Amount ($):",
            font=("TkDefaultFont", 11, "bold"),
        ).grid(row=0, column=0, padx=(0, 10))

        self.convert_amount_var = tk.StringVar()
        self.convert_entry = ttk.Entry(
            input_row,
            textvariable=self.convert_amount_var,
            font=("TkDefaultFont", 13),
        )
        self.convert_entry.grid(row=0, column=1, sticky="ew")
        self.convert_entry.bind("<Return>", lambda _event: self.convert_amount())
        self.convert_entry.focus_set()

        ttk.Button(
            input_row,
            text="Convert",
            command=self.convert_amount,
        ).grid(row=0, column=2, padx=(10, 0))

        # Quick presets
        presets_row = ttk.Frame(tab)
        presets_row.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        ttk.Label(presets_row, text="Quick examples:", foreground="#64748B").pack(
            side="left", padx=(0, 8)
        )
        for sample in ("$0.58", "$2.75", "$1.91", "$19.99", "$125.43"):
            ttk.Button(
                presets_row,
                text=sample,
                command=lambda val=sample: self._apply_preset(val),
            ).pack(side="left", padx=(0, 6))

        self.convert_error_var = tk.StringVar()
        self.convert_error_label = ttk.Label(
            tab,
            textvariable=self.convert_error_var,
            foreground="#DC2626",
        )
        self.convert_error_label.grid(row=2, column=0, sticky="w", pady=(0, 6))

        self.convert_panel = CoinBreakdownPanel(tab)
        self.convert_panel.grid(row=3, column=0, sticky="nsew")

    def _apply_preset(self, sample: str) -> None:
        self.convert_amount_var.set(sample)
        self.convert_amount()

    def convert_amount(self) -> ConversionResult | None:
        """Validate input, run conversion, update panel, and record history."""
        raw = self.convert_amount_var.get()
        try:
            inventory = self._get_inventory()
            result = convert_dollars(
                raw,
                denominations=self.active_denominations,
                round_half_cents=self.round_var.get(),
                inventory=inventory,
            )
        except ConversionError as exc:
            self.convert_error_var.set(str(exc))
            self.status_var.set("Conversion error.")
            return None

        self.convert_error_var.set("")
        self.convert_panel.display_result(result)
        mode = "till" if inventory is not None else "convert"
        self.history.add_conversion(result, mode=mode)
        self._refresh_history_view()
        self.status_var.set(
            f"Converted ${result.dollars:,.2f} -> {result.total_cents:,} cents "
            f"({result.total_coins} coins)."
        )
        return result

    def _build_change_tab(self) -> None:
        tab = ttk.Frame(self.notebook, padding=14)
        tab.columnconfigure(0, weight=1)
        self.notebook.add(tab, text="  Change Calculator  ")

        form = ttk.Frame(tab)
        form.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        ttk.Label(form, text="Price ($):", font=("TkDefaultFont", 11, "bold")).grid(
            row=0, column=0, padx=(0, 8)
        )
        self.price_var = tk.StringVar()
        price_entry = ttk.Entry(form, textvariable=self.price_var, font=("TkDefaultFont", 12))
        price_entry.grid(row=0, column=1, sticky="ew", padx=(0, 14))
        price_entry.bind("<Return>", lambda _event: self.calculate_change_action())

        ttk.Label(form, text="Tendered ($):", font=("TkDefaultFont", 11, "bold")).grid(
            row=0, column=2, padx=(0, 8)
        )
        self.tendered_var = tk.StringVar()
        tendered_entry = ttk.Entry(
            form, textvariable=self.tendered_var, font=("TkDefaultFont", 12)
        )
        tendered_entry.grid(row=0, column=3, sticky="ew")
        tendered_entry.bind("<Return>", lambda _event: self.calculate_change_action())

        ttk.Button(
            form,
            text="Calculate Change",
            command=self.calculate_change_action,
        ).grid(row=0, column=4, padx=(10, 0))

        self.change_error_var = tk.StringVar()
        ttk.Label(
            tab,
            textvariable=self.change_error_var,
            foreground="#DC2626",
        ).grid(row=1, column=0, sticky="w", pady=(0, 6))

        self.change_panel = CoinBreakdownPanel(tab)
        self.change_panel.grid(row=2, column=0, sticky="nsew")

    def calculate_change_action(self) -> None:
        """Compute change due and update the Change Calculator panel."""
        try:
            inventory = self._get_inventory()
            change = calculate_change(
                self.price_var.get(),
                self.tendered_var.get(),
                denominations=self.active_denominations,
                round_half_cents=self.round_var.get(),
                inventory=inventory,
            )
        except ConversionError as exc:
            self.change_error_var.set(str(exc))
            self.status_var.set("Change calculation error.")
            return

        self.change_error_var.set("")
        self.change_panel.display_result(change.breakdown)
        self.history.add_change(change)
        self._refresh_history_view()
        self.status_var.set(
            f"Change for ${change.price_dollars:,.2f} paid with "
            f"${change.tendered_dollars:,.2f}: ${change.change_dollars:,.2f}."
        )

    def _build_history_tab(self) -> None:
        tab = ttk.Frame(self.notebook, padding=14)
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(0, weight=1)
        self.notebook.add(tab, text="  History & Export  ")

        columns = ("mode", "dollars", "cents", "coins", "breakdown")
        self.history_tree = ttk.Treeview(tab, columns=columns, show="headings", height=10)
        self.history_tree.heading("mode", text="Mode")
        self.history_tree.heading("dollars", text="Dollars")
        self.history_tree.heading("cents", text="Total Cents")
        self.history_tree.heading("coins", text="Coins")
        self.history_tree.heading("breakdown", text="Breakdown")

        self.history_tree.column("mode", width=75, anchor="center")
        self.history_tree.column("dollars", width=95, anchor="e")
        self.history_tree.column("cents", width=95, anchor="e")
        self.history_tree.column("coins", width=70, anchor="e")
        self.history_tree.column("breakdown", width=320, anchor="w")

        scroll = ttk.Scrollbar(tab, orient="vertical", command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scroll.set)
        self.history_tree.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")

        bottom = ttk.Frame(tab)
        bottom.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        bottom.columnconfigure(0, weight=1)

        self.history_totals_var = tk.StringVar(value="No entries recorded yet.")
        ttk.Label(
            bottom,
            textvariable=self.history_totals_var,
            font=("TkDefaultFont", 10, "bold"),
        ).grid(row=0, column=0, sticky="w")

        btns = ttk.Frame(bottom)
        btns.grid(row=0, column=1, sticky="e")
        ttk.Button(
            btns, text="Export JSON", command=lambda: self._export_history("json")
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            btns, text="Export CSV", command=lambda: self._export_history("csv")
        ).pack(side="left", padx=(0, 6))
        ttk.Button(btns, text="Clear", command=self.clear_history).pack(side="left")

    def _refresh_history_view(self) -> None:
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

        for entry in self.history.entries:
            res = entry.result
            phrase = ", ".join(
                f"{count} {coin.label(count)}" for coin, count in res.coins
            )
            self.history_tree.insert(
                "",
                "end",
                values=(
                    entry.mode,
                    f"${res.dollars:,.2f}",
                    f"{res.total_cents:,}¢",
                    res.total_coins,
                    phrase,
                ),
            )

        if len(self.history) == 0:
            self.history_totals_var.set("No entries recorded yet.")
        else:
            total_dollars = self.history.total_cents_converted / 100
            self.history_totals_var.set(
                f"{len(self.history)} entries  |  "
                f"Total: ${total_dollars:,.2f} ({self.history.total_cents_converted:,}¢)  |  "
                f"{self.history.total_coins_dispensed:,} coins"
            )

    def clear_history(self) -> None:
        """Clear session history and update the table."""
        self.history.clear()
        self._refresh_history_view()
        self.status_var.set("Session history cleared.")

    def _export_history(self, fmt: str) -> None:
        if len(self.history) == 0:
            messagebox.showinfo("Export History", "No conversions to export yet.")
            return
        ext = f".{fmt}"
        path = filedialog.asksaveasfilename(
            title=f"Export History as {fmt.upper()}",
            defaultextension=ext,
            filetypes=[(f"{fmt.upper()} files", f"*{ext}"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            saved = (
                self.history.export_json(path)
                if fmt == "json"
                else self.history.export_csv(path)
            )
        except OSError as exc:
            messagebox.showerror("Export Failed", str(exc))
            return
        self.status_var.set(f"Exported {len(self.history)} entries to {saved}.")


def launch_gui() -> int:
    """Create the Tk root window and start the GUI event loop."""
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        raise RuntimeError(f"Unable to start GUI window: {exc}") from exc
    DollarsToCentsApp(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(launch_gui())
