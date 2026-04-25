"""Pure price-comparison logic, kept separate so it can be unit tested
without a database."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class ComparisonInput:
    key: str  # arbitrary server/shop identifier for the caller
    amount: Decimal


@dataclass(frozen=True)
class ComparisonOutput:
    key: str
    amount: Decimal
    diff_abs: Decimal
    diff_pct: float
    is_min: bool
    is_max: bool


def compare_prices(rows: list[ComparisonInput]) -> list[ComparisonOutput]:
    """Given a list of prices, return them annotated with min/max flags and
    absolute/percentage diff vs the cheapest.

    - Empty input -> empty output.
    - Ties on min/max both get flagged.
    - Percentage diff is relative to the cheapest amount; if cheapest == 0,
      percentage is 0.0 to avoid division by zero.
    """
    if not rows:
        return []

    amounts = [r.amount for r in rows]
    min_amount = min(amounts)
    max_amount = max(amounts)

    out: list[ComparisonOutput] = []
    for r in rows:
        diff_abs = r.amount - min_amount
        diff_pct = float(diff_abs) / float(min_amount) * 100.0 if min_amount > 0 else 0.0
        out.append(
            ComparisonOutput(
                key=r.key,
                amount=r.amount,
                diff_abs=diff_abs,
                diff_pct=diff_pct,
                is_min=r.amount == min_amount,
                is_max=r.amount == max_amount,
            )
        )
    return out
