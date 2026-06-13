from domain.value_objects.money import Money


class CartItem:
    code: str
    price: Money
    quantity: int

    def __init__(self, code: str, price: Money, quantity: int) -> None:
        self.code = code
        self.price = price
        self.quantity = quantity
        self._validate()

    def _validate(self) -> None:
        if not self.code:
            raise ValueError("code must not be empty")
        if self.quantity <= 0:
            raise ValueError("quantity must be positive")
