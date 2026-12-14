import pytest

from money import Money


def test_marketplace_split_adds_up():
    captured = Money(100_00, "USD")
    fee = captured.pct(1_000)            # 10%
    net = captured - fee
    reserve = net.pct(500)               # 5% of what the seller is owed
    payable = net - reserve
    assert (fee.amount, payable.amount, reserve.amount) == (10_00, 85_50, 4_50)
    assert fee.amount + payable.amount + reserve.amount == captured.amount


def test_half_rounds_to_even():
    assert Money(1_05, "USD").pct(5_000).amount == 52     # 52.5 -> 52
    assert Money(1_15, "USD").pct(5_000).amount == 58     # 57.5 -> 58


def test_subtracting_another_currency_is_refused():
    with pytest.raises(ValueError):
        Money(1_00, "USD") - Money(1_00, "EUR")
