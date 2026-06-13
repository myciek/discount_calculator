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

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, CartItem):
            return NotImplemented
        return self.code == other.code

    def __hash__(self) -> int:
        return hash(self.code)

    def __repr__(self) -> str:
        return f"CartItem(code='{self.code}', price={self.price}, quantity={self.quantity})"
