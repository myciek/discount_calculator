from decimal import Decimal

from domain.value_objects.discount import Discount
from domain.value_objects.money import Money


class PercentageDiscount(Discount):
    rate: Decimal
    product_code: str | None

    def __init__(self, rate: Decimal, product_code: str | None = None) -> None:
        super().__init__(product_code)
        self.rate = rate
        self._validate()

    def _validate(self) -> None:
        super()._validate()
        if not 0 < self.rate <= 100:
            raise ValueError(
                "PercentageDiscount rate must be between 0 (exclusive) and 100 (inclusive)"
            )

    def apply(self, price: Money, quantity: int) -> Money:
        line_total = price.amount * quantity
        discount_amount = int(line_total * self.rate / 100)
        discounted = line_total - discount_amount
        return Money(max(discounted, 0), price.currency)
