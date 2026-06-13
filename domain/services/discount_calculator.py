from domain.entities.cart_item import CartItem
from domain.value_objects.discount import Discount
from domain.value_objects.money import Money


class DiscountCalculator:
    discounts: list[Discount]

    def __init__(self, discounts: list[Discount]) -> None:
        if not discounts:
            raise ValueError("at least one discount is required")
        self.discounts = discounts
        self._validate_discounts()

    def _validate_discounts(self) -> None:
        # No duplicate product-specific discounts of the same type per product_code
        seen: set[tuple[str | None, type]] = set()
        for d in self.discounts:
            key = (d.product_code, type(d))
            if key in seen:
                raise ValueError(
                    f"duplicate {type(d).__name__} for product_code={d.product_code!r}"
                )
            seen.add(key)

    def calculate(self, items: list[CartItem]) -> Money:
        if not items:
            raise ValueError("at least one cart item is required")

        currency = items[0].price.currency
        total = 0

        for item in items:
            matching = self._matching_discounts(item)
            if not matching:
                total += item.price.amount * item.quantity
                continue

            best = self._best_discount(matching, item)
            line_total = best.apply(item.price, item.quantity)
            total += line_total.amount

        return Money(total, currency)

    def _matching_discounts(self, item: CartItem) -> list[Discount]:
        return [d for d in self.discounts if d.product_code is None or d.product_code == item.code]

    @staticmethod
    def _best_discount(discounts: list[Discount], item: CartItem) -> Discount:
        return min(
            discounts,
            key=lambda d: d.apply(item.price, item.quantity).amount,
        )
