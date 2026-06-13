from decimal import Decimal

import pytest

from domain.entities.cart_item import CartItem
from domain.services.discount_calculator import DiscountCalculator
from domain.value_objects.fixed_discount import FixedDiscount
from domain.value_objects.money import Money
from domain.value_objects.percentage_discount import PercentageDiscount
from domain.value_objects.volume_discount import VolumeDiscount


class TestCalculatorCreation:
    def test_empty_discounts_raises(self) -> None:
        with pytest.raises(ValueError, match="at least one discount"):
            DiscountCalculator([])

    def test_single_discount_ok(self) -> None:
        disc = FixedDiscount(Money(10, "EUR"))
        calc = DiscountCalculator([disc])
        assert len(calc.discounts) == 1


class TestCalculateSingleCurrency:
    def test_no_matching_discounts(self) -> None:
        calc = DiscountCalculator([FixedDiscount(Money(50, "EUR"), product_code="OTHER")])
        items = [CartItem("ITEM1", Money(100, "EUR"), 1)]
        totals = calc.calculate(items)
        assert len(totals) == 1
        assert totals[0].amount == 100

    def test_general_discount_applies_to_all(self) -> None:
        calc = DiscountCalculator([FixedDiscount(Money(20, "EUR"))])
        items = [
            CartItem("A", Money(100, "EUR"), 1),
            CartItem("B", Money(200, "EUR"), 1),
        ]
        totals = calc.calculate(items)
        assert totals[0].amount == 260  # (100-20) + (200-20)

    def test_product_specific_discount(self) -> None:
        calc = DiscountCalculator([FixedDiscount(Money(30, "EUR"), product_code="A")])
        items = [
            CartItem("A", Money(100, "EUR"), 1),
            CartItem("B", Money(100, "EUR"), 1),
        ]
        totals = calc.calculate(items)
        assert totals[0].amount == 170  # (100-30) + 100

    def test_best_discount_wins_per_item(self) -> None:
        calc = DiscountCalculator(
            [
                FixedDiscount(Money(10, "EUR")),  # 10 off
                PercentageDiscount(Decimal("50")),  # 50% off
            ]
        )
        items = [CartItem("X", Money(100, "EUR"), 1)]
        totals = calc.calculate(items)
        # 50% off = 50, fixed 10 off = 90 → percentage wins
        assert totals[0].amount == 50

    def test_volume_discount_threshold(self) -> None:
        calc = DiscountCalculator([VolumeDiscount(Money(50, "EUR"), min_quantity=3)])
        items = [CartItem("X", Money(100, "EUR"), 2)]
        totals = calc.calculate(items)
        assert totals[0].amount == 200  # no discount, below threshold

    def test_volume_discount_applied(self) -> None:
        calc = DiscountCalculator([VolumeDiscount(Money(50, "EUR"), min_quantity=3)])
        items = [CartItem("X", Money(100, "EUR"), 5)]
        totals = calc.calculate(items)
        assert totals[0].amount == 450  # 500 - 50


class TestCalculateMultiCurrency:
    def test_two_currencies(self) -> None:
        calc = DiscountCalculator(
            [
                FixedDiscount(Money(10, "EUR")),
                FixedDiscount(Money(5, "USD")),
            ]
        )
        items = [
            CartItem("A", Money(100, "EUR"), 1),
            CartItem("B", Money(50, "USD"), 1),
        ]
        totals = calc.calculate(items)
        assert len(totals) == 2
        result = {t.currency: t.amount for t in totals}
        assert result["EUR"] == 90  # 100 - 10
        assert result["USD"] == 45  # 50 - 5

    def test_currency_filtered_discounts(self) -> None:
        # USD discount should not apply to EUR items
        calc = DiscountCalculator([FixedDiscount(Money(10, "USD"))])
        items = [CartItem("A", Money(100, "EUR"), 1)]
        totals = calc.calculate(items)
        assert totals[0].amount == 100  # no discount applied
        assert totals[0].currency == "EUR"

    def test_empty_items_raises(self) -> None:
        calc = DiscountCalculator([FixedDiscount(Money(10, "EUR"))])
        with pytest.raises(ValueError, match="at least one cart item"):
            calc.calculate([])
