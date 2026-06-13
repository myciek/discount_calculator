from domain.value_objects.discount import Discount


class DiscountRepository:
    def __init__(self, discounts: list[Discount] | None = None) -> None:
        self._discounts = discounts or []

    def add(self, discount: Discount) -> None:
        self._discounts.append(discount)

    def get_all(self) -> list[Discount]:
        return list(self._discounts)
