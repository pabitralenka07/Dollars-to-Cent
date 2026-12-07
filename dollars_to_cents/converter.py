"""Core dollar-to-cent and minimum-coin conversion logic using exact Decimal math."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Mapping, Sequence


class ConversionError(ValueError):
    """Base error raised when an input amount or coin configuration is invalid."""


class InsufficientTenderError(ConversionError):
    """Raised when the amount tendered is less than the item price."""


class InsufficientCoinsError(ConversionError):
    """Raised when exact change cannot be formed from the available coin inventory."""


@dataclass(frozen=True, slots=True)
class CoinType:
    """Represents a single coin denomination."""

    name: str
    plural: str
    value_cents: int
    symbol: str

    def label(self, count: int) -> str:
        """Return singular or plural coin name based on count."""
        return self.name if count == 1 else self.plural


QUARTER = CoinType(name="quarter", plural="quarters", value_cents=25, symbol="25¢")
DIME = CoinType(name="dime", plural="dimes", value_cents=10, symbol="10¢")
NICKEL = CoinType(name="nickel", plural="nickels", value_cents=5, symbol="5¢")
PENNY = CoinType(name="penny", plural="pennies", value_cents=1, symbol="1¢")

HALF_DOLLAR = CoinType(
    name="half dollar", plural="half dollars", value_cents=50, symbol="50¢"
)
DOLLAR_COIN = CoinType(
    name="dollar coin", plural="dollar coins", value_cents=100, symbol="$1"
)

STANDARD_COINS: tuple[CoinType, ...] = (QUARTER, DIME, NICKEL, PENNY)
EXTENDED_COINS: tuple[CoinType, ...] = (
    DOLLAR_COIN,
    HALF_DOLLAR,
    QUARTER,
    DIME,
    NICKEL,
    PENNY,
)

_CENT_QUANTIZER = Decimal("0.01")
_MAX_BOUNDED_DP_CENTS = 200_000  # $2,000.00 cap to keep bounded DP memory fast


@dataclass(frozen=True, slots=True)
class ConversionResult:
    """Result of converting a dollar amount into cents and coins."""

    input_raw: str
    dollars: Decimal
    total_cents: int
    coins: tuple[tuple[CoinType, int], ...]

    @property
    def total_coins(self) -> int:
        """Total number of coins across all denominations."""
        return sum(count for _, count in self.coins)

    @property
    def non_zero_coins(self) -> list[tuple[CoinType, int]]:
        """Only denominations with at least one coin."""
        return [(coin, count) for coin, count in self.coins if count > 0]

    def to_dict(self) -> dict[str, object]:
        """Serialize conversion result to a JSON-friendly dictionary."""
        return {
            "input": self.input_raw,
            "dollars": f"{self.dollars:.2f}",
            "total_cents": self.total_cents,
            "total_coins": self.total_coins,
            "coins": {coin.plural: count for coin, count in self.coins},
        }


@dataclass(frozen=True, slots=True)
class ChangeResult:
    """Result of computing change due between a price and tendered amount."""

    price_dollars: Decimal
    tendered_dollars: Decimal
    change_dollars: Decimal
    breakdown: ConversionResult

    def to_dict(self) -> dict[str, object]:
        """Serialize change result to a JSON-friendly dictionary."""
        return {
            "price_dollars": f"{self.price_dollars:.2f}",
            "tendered_dollars": f"{self.tendered_dollars:.2f}",
            "change_dollars": f"{self.change_dollars:.2f}",
            "breakdown": self.breakdown.to_dict(),
        }


def _clean_dollar_text(raw: str) -> str:
    """Normalize user-entered currency string before Decimal parsing."""
    text = raw.strip()
    if not text:
        raise ConversionError("Please enter a dollar amount (e.g., 2.75 or $2.75).")

    # Allow optional leading '$' and thousands separators, e.g. "$1,234.56".
    if text.startswith("$"):
        text = text[1:].strip()
    elif text.startswith(("+$", "-$")):
        sign = text[0]
        text = sign + text[2:].strip()

    if "$" in text:
        raise ConversionError(f"Invalid dollar format: {raw!r}.")

    # Reject underscores (accepted by Python Decimal) and empty after stripping '$'.
    if not text or "_" in text:
        raise ConversionError(f"Invalid dollar amount: {raw!r}.")

    return text.replace(",", "")


def parse_dollar_amount(
    raw: str | int | float | Decimal,
    *,
    round_half_cents: bool = False,
) -> Decimal:
    """Parse a dollar value into a non-negative Decimal quantized to 2 decimal places."""
    if isinstance(raw, bool):
        raise ConversionError("Boolean values are not valid dollar amounts.")

    if isinstance(raw, Decimal):
        dec = raw
    elif isinstance(raw, int):
        dec = Decimal(raw)
    elif isinstance(raw, float):
        # Convert float via str() to avoid binary float artifacts like 0.29 -> 0.28999999...
        dec = Decimal(str(raw))
    elif isinstance(raw, str):
        cleaned = _clean_dollar_text(raw)
        try:
            dec = Decimal(cleaned)
        except InvalidOperation as exc:
            raise ConversionError(f"Invalid dollar amount: {raw!r}.") from exc
    else:
        raise ConversionError(f"Unsupported type for dollar amount: {type(raw).__name__}.")

    if not dec.is_finite():
        raise ConversionError("Dollar amount must be a finite number.")
    if dec < 0:
        raise ConversionError("Dollar amount cannot be negative.")

    normalized = dec.normalize()
    exponent = normalized.as_tuple().exponent
    if isinstance(exponent, int) and exponent < -2 and not round_half_cents:
        raise ConversionError(
            f"Dollar amount {raw!r} has more than 2 decimal places. "
            "Enable rounding to round to the nearest cent."
        )

    return dec.quantize(_CENT_QUANTIZER, rounding=ROUND_HALF_UP)


def dollars_to_cents(
    amount: str | int | float | Decimal,
    *,
    round_half_cents: bool = False,
) -> tuple[Decimal, int]:
    """Convert a dollar amount to an exact (Decimal dollars, integer cents) tuple."""
    quantized = parse_dollar_amount(amount, round_half_cents=round_half_cents)
    total_cents = int(quantized * 100)
    return quantized, total_cents


def _validate_denominations(denominations: Sequence[CoinType]) -> tuple[CoinType, ...]:
    """Validate and sort coin denominations in descending order of value."""
    if not denominations:
        raise ConversionError("At least one coin denomination is required.")

    seen_values: set[int] = set()
    for coin in denominations:
        if coin.value_cents <= 0:
            raise ConversionError(
                f"Coin {coin.name!r} must have a positive cent value."
            )
        if coin.value_cents in seen_values:
            raise ConversionError(
                f"Duplicate coin value detected: {coin.value_cents} cents."
            )
        seen_values.add(coin.value_cents)

    return tuple(sorted(denominations, key=lambda c: c.value_cents, reverse=True))


def cents_to_coins(
    total_cents: int,
    denominations: Sequence[CoinType] = STANDARD_COINS,
) -> tuple[tuple[CoinType, int], ...]:
    """Break total cents into the fewest coins using a greedy algorithm."""
    if isinstance(total_cents, bool) or not isinstance(total_cents, int):
        raise ConversionError("Total cents must be an integer.")
    if total_cents < 0:
        raise ConversionError("Total cents cannot be negative.")

    ordered = _validate_denominations(denominations)
    remaining = total_cents
    breakdown: list[tuple[CoinType, int]] = []

    for coin in ordered:
        if remaining >= coin.value_cents:
            count, remaining = divmod(remaining, coin.value_cents)
        else:
            count = 0
        breakdown.append((coin, count))

    if remaining != 0:
        raise ConversionError(
            f"Cannot represent {total_cents} cents exactly using the selected coins."
        )

    return tuple(breakdown)


def cents_to_coins_with_inventory(
    total_cents: int,
    inventory: Mapping[CoinType, int],
    denominations: Sequence[CoinType] = STANDARD_COINS,
) -> tuple[tuple[CoinType, int], ...]:
    """Find the minimum-coin breakdown subject to available coin counts in a till."""
    if isinstance(total_cents, bool) or not isinstance(total_cents, int):
        raise ConversionError("Total cents must be an integer.")
    if total_cents < 0:
        raise ConversionError("Total cents cannot be negative.")

    ordered = _validate_denominations(denominations)
    if total_cents == 0:
        return tuple((coin, 0) for coin in ordered)

    max_available_cents = 0
    for coin in ordered:
        available = inventory.get(coin, 0)
        if available < 0:
            raise ConversionError(
                f"Inventory count for {coin.plural} cannot be negative."
            )
        max_available_cents += coin.value_cents * available

    if total_cents > max_available_cents:
        raise InsufficientCoinsError(
            f"Till only holds {max_available_cents} cents, cannot make {total_cents} cents."
        )

    if total_cents > _MAX_BOUNDED_DP_CENTS:
        raise ConversionError(
            f"Bounded coin solver supports up to ${_MAX_BOUNDED_DP_CENTS / 100:,.2f} at once."
        )

    # Bounded knapsack DP with binary splitting and per-bundle decision bitflags.
    inf = total_cents + 1
    dp = [inf] * (total_cents + 1)
    dp[0] = 0
    steps: list[tuple[int, int, bytearray]] = []

    for coin_idx, coin in enumerate(ordered):
        limit = inventory.get(coin, 0)
        if limit <= 0 or coin.value_cents > total_cents:
            continue

        # Binary-split `limit` into power-of-two bundles.
        bundles: list[int] = []
        k = 1
        rem_limit = limit
        while k <= rem_limit:
            bundles.append(k)
            rem_limit -= k
            k *= 2
        if rem_limit > 0:
            bundles.append(rem_limit)

        for bundle in bundles:
            weight = bundle * coin.value_cents
            if weight > total_cents:
                continue
            took = bytearray(total_cents + 1)
            for amt in range(total_cents, weight - 1, -1):
                candidate = dp[amt - weight] + bundle
                if candidate < dp[amt]:
                    dp[amt] = candidate
                    took[amt] = 1
            steps.append((coin_idx, bundle, took))

    if dp[total_cents] >= inf:
        raise InsufficientCoinsError(
            f"Exact change for {total_cents} cents cannot be made with available coins."
        )

    counts = [0] * len(ordered)
    curr = total_cents
    for coin_idx, bundle, took in reversed(steps):
        if took[curr]:
            counts[coin_idx] += bundle
            curr -= bundle * ordered[coin_idx].value_cents

    return tuple((ordered[idx], counts[idx]) for idx in range(len(ordered)))


def convert_dollars(
    raw: str | int | float | Decimal,
    *,
    denominations: Sequence[CoinType] = STANDARD_COINS,
    round_half_cents: bool = False,
    inventory: Mapping[CoinType, int] | None = None,
) -> ConversionResult:
    """Convert a dollar input directly into total cents and a minimum coin breakdown."""
    quantized, total_cents = dollars_to_cents(raw, round_half_cents=round_half_cents)
    coins = (
        cents_to_coins_with_inventory(total_cents, inventory, denominations=denominations)
        if inventory is not None
        else cents_to_coins(total_cents, denominations=denominations)
    )
    return ConversionResult(
        input_raw=str(raw).strip(),
        dollars=quantized,
        total_cents=total_cents,
        coins=coins,
    )


def calculate_change(
    price: str | int | float | Decimal,
    tendered: str | int | float | Decimal,
    *,
    denominations: Sequence[CoinType] = STANDARD_COINS,
    round_half_cents: bool = False,
    inventory: Mapping[CoinType, int] | None = None,
) -> ChangeResult:
    """Calculate change due from price and tendered amount, plus coin breakdown."""
    price_dec, price_cents = dollars_to_cents(price, round_half_cents=round_half_cents)
    tendered_dec, tendered_cents = dollars_to_cents(
        tendered, round_half_cents=round_half_cents
    )

    if tendered_cents < price_cents:
        shortfall = (price_cents - tendered_cents) / 100
        raise InsufficientTenderError(
            f"Amount tendered (${tendered_dec:.2f}) is less than price "
            f"(${price_dec:.2f}); short by ${shortfall:.2f}."
        )

    change_cents = tendered_cents - price_cents
    change_dec = Decimal(change_cents) / Decimal(100)
    coins = (
        cents_to_coins_with_inventory(change_cents, inventory, denominations=denominations)
        if inventory is not None
        else cents_to_coins(change_cents, denominations=denominations)
    )
    breakdown = ConversionResult(
        input_raw=f"{change_dec:.2f}",
        dollars=change_dec.quantize(_CENT_QUANTIZER),
        total_cents=change_cents,
        coins=coins,
    )
    return ChangeResult(
        price_dollars=price_dec,
        tendered_dollars=tendered_dec,
        change_dollars=breakdown.dollars,
        breakdown=breakdown,
    )
