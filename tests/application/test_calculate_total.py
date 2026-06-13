from application.use_cases.calculate_total import CalculateTotalUseCase
from domain.entities.cart_item import CartItem
from domain.value_objects.fixed_discount import FixedDiscount
from domain.value_objects.money import Money


class TestCalculateTotalUseCase:
    def test_single_item_with_discount(self) -> None:
        discounts = [FixedDiscount(Money(20, "EUR"), product_code="A")]
        use_case = CalculateTotalUseCase(discounts)
        items = [CartItem("A", Money(100, "EUR"), 2)]
        totals = use_case.execute(items)
        assert len(totals) == 1
        assert totals[0].amount == 180  # 200 - 20
        assert totals[0].currency == "EUR"

    def test_multiple_items_mixed_currencies(self) -> None:
        discounts = [
            FixedDiscount(Money(10, "EUR")),
            FixedDiscount(Money(5, "USD")),
        ]
        use_case = CalculateTotalUseCase(discounts)
        items = [
            CartItem("X", Money(100, "EUR"), 1),
            CartItem("Y", Money(50, "USD"), 1),
        ]
        totals = use_case.execute(items)
        assert len(totals) == 2
        result = {t.currency: t.amount for t in totals}
        assert result["EUR"] == 90
        assert result["USD"] == 45

    def test_no_discounts(self) -> None:
        use_case = CalculateTotalUseCase([FixedDiscount(Money(10, "EUR"), product_code="OTHER")])
        items = [CartItem("A", Money(50, "EUR"), 1)]
        totals = use_case.execute(items)
        assert totals[0].amount == 50
