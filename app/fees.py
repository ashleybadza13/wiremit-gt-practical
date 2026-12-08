from decimal import Decimal, ROUND_HALF_UP


def calculate_fee(amount: Decimal | str | int | float) -> Decimal:
    """Return 3% of amount, with a USD 2 minimum, rounded to cents."""
    value = Decimal(str(amount))
    if not value.is_finite() or value <= 0:
        raise ValueError("amount must be a finite positive number")
    fee = (value * Decimal("0.03")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return max(fee, Decimal("2.00"))
