import pytest

from domain.value_objects.money import Money


class TestMoneyCreation:
    def test_valid_money(self) -> None:
        m = Money(100, "EUR")
        assert m.amount == 100
        assert m.currency == "EUR"

    def test_zero_amount(self) -> None:
        m = Money(0, "USD")
        assert m.amount == 0

    def test_negative_amount_raises(self) -> None:
        with pytest.raises(ValueError, match="non-negative"):
            Money(-10, "EUR")

    def test_invalid_currency_lowercase_raises(self) -> None:
        with pytest.raises(ValueError, match="currency"):
            Money(100, "eur")

    def test_invalid_currency_short_raises(self) -> None:
        with pytest.raises(ValueError, match="currency"):
            Money(100, "EU")

    def test_invalid_currency_empty_raises(self) -> None:
        with pytest.raises(ValueError, match="currency"):
            Money(100, "")
