from decimal import Decimal

import pytest

from app.fees import calculate_fee


@pytest.mark.parametrize(("amount", "expected"), [
    ("10.00", "2.00"), ("50.00", "2.00"), ("66.67", "2.00"),
    ("100.00", "3.00"), ("1000.00", "30.00"),
])
def test_fee_examples(amount, expected):
    assert calculate_fee(Decimal(amount)) == Decimal(expected)


def test_fee_rounds_to_cents():
    assert calculate_fee("75.55") == Decimal("2.27")


@pytest.mark.parametrize("amount", ["NaN", "Infinity", "0", "-1"])
def test_fee_rejects_non_positive_or_non_finite_amounts(amount):
    with pytest.raises(ValueError):
        calculate_fee(amount)
