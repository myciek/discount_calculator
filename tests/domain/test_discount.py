from decimal import Decimal

import pytest

from domain.value_objects.fixed_discount import FixedDiscount
from domain.value_objects.money import Money
from domain.value_objects.percentage_discount import PercentageDiscount
from domain.value_objects.volume_discount import VolumeDiscount


class TestFixedDiscount:
    def test_apply_reduces_line_total(self) -> None:
        disc = FixedDiscount(Money(50, "EUR"))
        result = disc.apply(Money(200, "EUR"), 1)
        assert result.amount == 150

    def test_apply_multiple_quantity(self) -> None:
        disc = FixedDiscount(Money(100, "EUR"))
        result = disc.apply(Money(200, "EUR"), 3)
        assert result.amount == 500  # 600 - 100

    def test_apply_floor_at_zero(self) -> None:
        disc = FixedDiscount(Money(500, "EUR"))
        result = disc.apply(Money(200, "EUR"), 1)
        assert result.amount == 0

    def test_currency_mismatch_raises(self) -> None:
        disc = FixedDiscount(Money(50, "USD"))
        with pytest.raises(ValueError, match="currency mismatch"):
            disc.apply(Money(200, "EUR"), 1)

    def test_currency_compatible(self) -> None:
        disc = FixedDiscount(Money(50, "EUR"))
        assert disc.currency_compatible("EUR") is True
        assert disc.currency_compatible("USD") is False

    def test_zero_amount_raises(self) -> None:
        with pytest.raises(ValueError, match="positive"):
            FixedDiscount(Money(0, "EUR"))

    def test_product_code_scoping(self) -> None:
        disc = FixedDiscount(Money(50, "EUR"), product_code="ITEM1")
        assert disc.product_code == "ITEM1"

    def test_product_code_all_products(self) -> None:
        disc = FixedDiscount(Money(50, "EUR"))
        assert disc.product_code is None


class TestPercentageDiscount:
    def test_apply_ten_percent(self) -> None:
        disc = PercentageDiscount(Decimal("10"))
        result = disc.apply(Money(500, "EUR"), 2)
        assert result.amount == 900  # 1000 - 100

    def test_apply_twenty_five_percent(self) -> None:
        disc = PercentageDiscount(Decimal("25"))
        result = disc.apply(Money(200, "EUR"), 4)
        assert result.amount == 600  # 800 - 200

    def test_floor_at_zero(self) -> None:
        disc = PercentageDiscount(Decimal("100"))
        result = disc.apply(Money(100, "EUR"), 1)
        assert result.amount == 0

    def test_currency_compatible_all(self) -> None:
        disc = PercentageDiscount(Decimal("10"))
        assert disc.currency_compatible("EUR") is True
        assert disc.currency_compatible("USD") is True

    def test_rate_zero_raises(self) -> None:
        with pytest.raises(ValueError, match="rate"):
            PercentageDiscount(Decimal("0"))

    def test_rate_over_100_raises(self) -> None:
        with pytest.raises(ValueError, match="rate"):
            PercentageDiscount(Decimal("101"))

    def test_rate_100_allowed(self) -> None:
        disc = PercentageDiscount(Decimal("100"))
        result = disc.apply(Money(200, "EUR"), 1)
        assert result.amount == 0


class TestVolumeDiscount:
    def test_apply_above_threshold(self) -> None:
        disc = VolumeDiscount(Money(100, "EUR"), min_quantity=3)
        result = disc.apply(Money(300, "EUR"), 5)
        assert result.amount == 1400  # 1500 - 100

    def test_no_discount_below_threshold(self) -> None:
        disc = VolumeDiscount(Money(100, "EUR"), min_quantity=3)
        result = disc.apply(Money(300, "EUR"), 2)
        assert result.amount == 600

    def test_apply_at_exact_threshold(self) -> None:
        disc = VolumeDiscount(Money(100, "EUR"), min_quantity=3)
        result = disc.apply(Money(300, "EUR"), 3)
        assert result.amount == 800  # 900 - 100

    def test_currency_mismatch_raises(self) -> None:
        disc = VolumeDiscount(Money(50, "USD"), min_quantity=2)
        with pytest.raises(ValueError, match="currency mismatch"):
            disc.apply(Money(200, "EUR"), 2)

    def test_currency_compatible(self) -> None:
        disc = VolumeDiscount(Money(50, "EUR"), min_quantity=2)
        assert disc.currency_compatible("EUR") is True
        assert disc.currency_compatible("USD") is False

    def test_min_quantity_less_than_two_raises(self) -> None:
        with pytest.raises(ValueError, match="min_quantity"):
            VolumeDiscount(Money(50, "EUR"), min_quantity=1)

    def test_zero_amount_raises(self) -> None:
        with pytest.raises(ValueError, match="positive"):
            VolumeDiscount(Money(0, "EUR"), min_quantity=2)
