from collections.abc import Sequence

from domain.entities.cart_item import CartItem
from domain.value_objects.discount import Discount
from domain.value_objects.money import Money


class DiscountCalculator:
    discounts: Sequence[Discount]

    def __init__(self, discounts: Sequence[Discount]) -> None:
        if not discounts:
            raise ValueError("at least one discount is required")
        self.discounts = discounts

    def calculate(self, items: list[CartItem]) -> list[Money]:
        if not items:
            raise ValueError("at least one cart item is required")

        by_currency: dict[str, list[CartItem]] = {}
        for item in items:
            by_currency.setdefault(item.price.currency, []).append(item)

        totals: list[Money] = []
        for currency, currency_items in by_currency.items():
            total = 0
            for item in currency_items:
                matching = self._matching_discounts(item)
                if not matching:
                    total += item.price.amount * item.quantity
                    continue

                best = self._best_discount(matching, item)
                line_total = best.apply(item.price, item.quantity)
                total += line_total.amount

            totals.append(Money(total, currency))

        return totals

    def _matching_discounts(self, item: CartItem) -> list[Discount]:
        return [
            d
            for d in self.discounts
            if (d.product_code is None or d.product_code == item.code)
            and d.currency_compatible(item.price.currency)
        ]

    @staticmethod
    def _best_discount(discounts: list[Discount], item: CartItem) -> Discount:
        return min(
            discounts,
            key=lambda d: d.apply(item.price, item.quantity).amount,
        )
