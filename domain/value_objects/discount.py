from abc import ABC, abstractmethod

from domain.value_objects.money import Money


class Discount(ABC):
    product_code: str | None

    def __init__(self, product_code: str | None = None) -> None:
        self.product_code = product_code

    def _validate(self) -> None:
        if self.product_code is not None and self.product_code == "":
            raise ValueError("product_code must not be empty")

    @abstractmethod
    def apply(self, price: Money, quantity: int) -> Money: ...

    def currency_compatible(self, currency: str) -> bool:
        return True
