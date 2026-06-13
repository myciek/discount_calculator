from domain.value_objects.discount import Discount
from domain.value_objects.money import Money


class VolumeDiscount(Discount):
    amount: Money
    min_quantity: int
    product_code: str | None

    def __init__(self, amount: Money, min_quantity: int, product_code: str | None = None) -> None:
        super().__init__(product_code)
        self.amount = amount
        self.min_quantity = min_quantity
        self._validate()

    def _validate(self) -> None:
        super()._validate()
        if self.amount.amount <= 0:
            raise ValueError("VolumeDiscount amount must be positive")
        if self.min_quantity < 2:
            raise ValueError("VolumeDiscount min_quantity must be at least 2")

    def currency_compatible(self, currency: str) -> bool:
        return self.amount.currency == currency

    def apply(self, price: Money, quantity: int) -> Money:
        if price.currency != self.amount.currency:
            raise ValueError(
                f"currency mismatch: item={price.currency}, discount={self.amount.currency}"
            )
        if quantity < self.min_quantity:
            line_total = price.amount * quantity
            return Money(line_total, price.currency)
        line_total = price.amount * quantity
        discounted = line_total - self.amount.amount
        return Money(max(discounted, 0), price.currency)
