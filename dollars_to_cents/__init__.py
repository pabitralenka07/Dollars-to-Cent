"""Dollars to Cents — pure-Python currency-to-coin conversion toolkit."""

from .converter import (
    EXTENDED_COINS,
    STANDARD_COINS,
    ChangeResult,
    CoinType,
    ConversionError,
    ConversionResult,
    InsufficientCoinsError,
    InsufficientTenderError,
    calculate_change,
    cents_to_coins,
    cents_to_coins_with_inventory,
    convert_dollars,
    dollars_to_cents,
    parse_dollar_amount,
)
from .history import ConversionHistory, HistoryEntry

__all__ = [
    "EXTENDED_COINS",
    "STANDARD_COINS",
    "ChangeResult",
    "CoinType",
    "ConversionError",
    "ConversionHistory",
    "ConversionResult",
    "HistoryEntry",
    "InsufficientCoinsError",
    "InsufficientTenderError",
    "calculate_change",
    "cents_to_coins",
    "cents_to_coins_with_inventory",
    "convert_dollars",
    "dollars_to_cents",
    "parse_dollar_amount",
]
