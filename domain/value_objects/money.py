class Money:
    amount: int
    currency: str

    def __init__(self, amount: int, currency: str) -> None:
        self.amount = amount
        self.currency = currency
        self._validate()

    def _validate(self) -> None:
        if self.amount < 0:
            raise ValueError("amount must be non-negative")
        if not self.currency or len(self.currency) != 3 or not self.currency.isupper():
            raise ValueError("currency must be a 3-letter uppercase code")
