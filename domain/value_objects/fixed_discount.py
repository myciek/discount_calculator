from domain.value_objects.discount import Discount
from domain.value_objects.money import Money


class FixedDiscount(Discount):
    amount: Money
    product_code: str | None

    def __init__(self, amount: Money, product_code: str | None = None) -> None:
        super().__init__(product_code)
        self.amount = amount
        self._validate()

    def _validate(self) -> None:
        super()._validate()
        if self.amount.amount <= 0:
            raise ValueError("FixedDiscount amount must be positive")

    def currency_compatible(self, currency: str) -> bool:
        return self.amount.currency == currency

    def apply(self, price: Money, quantity: int) -> Money:
        if price.currency != self.amount.currency:
            raise ValueError(
                f"currency mismatch: item={price.currency}, discount={self.amount.currency}"
            )
        line_total = price.amount * quantity
        discounted = line_total - self.amount.amount
        return Money(max(discounted, 0), price.currency)
