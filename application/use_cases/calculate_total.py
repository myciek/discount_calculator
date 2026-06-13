from collections.abc import Sequence

from domain.entities.cart_item import CartItem
from domain.services.discount_calculator import DiscountCalculator
from domain.value_objects.discount import Discount
from domain.value_objects.money import Money


class CalculateTotalUseCase:
    def __init__(self, discounts: Sequence[Discount]) -> None:
        self.calculator = DiscountCalculator(discounts)

    def execute(self, items: list[CartItem]) -> list[Money]:
        return self.calculator.calculate(items)
