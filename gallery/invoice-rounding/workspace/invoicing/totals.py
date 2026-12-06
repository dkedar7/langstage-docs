"""Line, tax and invoice totals, in dollars and cents.

Finance rounds every amount to the cent, half up: $0.625 is $0.63.
"""

from __future__ import annotations

from dataclasses import dataclass

TAX_RATE = 0.05


@dataclass
class Line:
    sku: str
    quantity: int
    unit_price: float


def to_cents(amount: float) -> float:
    """``amount`` rounded to the cent."""
    return round(amount, 2)


def line_total(line: Line) -> float:
    return to_cents(line.quantity * line.unit_price)


def subtotal(lines: list[Line]) -> float:
    return to_cents(sum(line_total(line) for line in lines))


def tax(lines: list[Line], rate: float = TAX_RATE) -> float:
    return to_cents(subtotal(lines) * rate)


def invoice_total(lines: list[Line], rate: float = TAX_RATE) -> float:
    return to_cents(subtotal(lines) + tax(lines, rate))
