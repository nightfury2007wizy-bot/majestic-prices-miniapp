from __future__ import annotations

from decimal import Decimal

from app.compare import ComparisonInput, compare_prices


def test_empty():
    assert compare_prices([]) == []


def test_basic_min_max_and_diff():
    rows = [
        ComparisonInput("a", Decimal("100")),
        ComparisonInput("b", Decimal("120")),
        ComparisonInput("c", Decimal("150")),
    ]
    out = {r.key: r for r in compare_prices(rows)}
    assert out["a"].is_min and not out["a"].is_max
    assert out["c"].is_max and not out["c"].is_min
    assert out["a"].diff_abs == Decimal("0")
    assert out["b"].diff_abs == Decimal("20")
    assert abs(out["c"].diff_pct - 50.0) < 1e-6


def test_ties_min_and_max():
    rows = [
        ComparisonInput("a", Decimal("10")),
        ComparisonInput("b", Decimal("10")),
        ComparisonInput("c", Decimal("20")),
        ComparisonInput("d", Decimal("20")),
    ]
    out = {r.key: r for r in compare_prices(rows)}
    assert out["a"].is_min and out["b"].is_min
    assert out["c"].is_max and out["d"].is_max
    assert out["a"].diff_abs == Decimal("0")
    assert out["c"].diff_abs == Decimal("10")


def test_zero_min_handles_div_zero():
    rows = [
        ComparisonInput("a", Decimal("0")),
        ComparisonInput("b", Decimal("5")),
    ]
    out = {r.key: r for r in compare_prices(rows)}
    assert out["a"].is_min
    assert out["b"].diff_pct == 0.0
    assert out["b"].diff_abs == Decimal("5")


def test_single_row():
    rows = [ComparisonInput("solo", Decimal("42"))]
    out = compare_prices(rows)
    assert len(out) == 1
    assert out[0].is_min and out[0].is_max
    assert out[0].diff_abs == Decimal("0")
    assert out[0].diff_pct == 0.0
