import csv
import sys
from decimal import Decimal, InvalidOperation

from application.use_cases.calculate_total import CalculateTotalUseCase
from domain.entities.cart_item import CartItem
from domain.value_objects.discount import Discount
from domain.value_objects.fixed_discount import FixedDiscount
from domain.value_objects.money import Money
from domain.value_objects.percentage_discount import PercentageDiscount
from domain.value_objects.volume_discount import VolumeDiscount


def parse_discount(row: dict[str, str]) -> Discount:
    dtype = row["type"].strip().lower()
    product_code = row.get("product_code", "").strip() or None

    if dtype == "fixed":
        amount = Money(int(row["amount"]), row["currency"].strip().upper())
        return FixedDiscount(amount, product_code)
    elif dtype == "percentage":
        rate = Decimal(row["rate"].strip())
        return PercentageDiscount(rate, product_code)
    elif dtype == "volume":
        amount = Money(int(row["amount"]), row["currency"].strip().upper())
        min_qty = int(row["min_quantity"].strip())
        return VolumeDiscount(amount, min_qty, product_code)
    else:
        raise ValueError(f"unknown discount type: {dtype}")


def parse_item(row: dict[str, str]) -> CartItem:
    code = row["code"].strip().upper()
    price = Money(int(row["price_amount"]), row["price_currency"].strip().upper())
    quantity = int(row["quantity"].strip())
    return CartItem(code, price, quantity)


def read_csv(filepath: str) -> tuple[list[Discount], list[CartItem]]:
    discounts: list[Discount] = []
    items: list[CartItem] = []
    section: str | None = None

    with open(filepath) as f:
        for line in f:
            stripped = line.strip()
            if stripped == "[discounts]":
                section = "discounts"
                header = next(f).strip().split(",")
                continue
            elif stripped == "[items]":
                section = "items"
                header = next(f).strip().split(",")
                continue

            if not stripped or stripped.startswith("#"):
                continue

            values = next(csv.reader([stripped]))

            if section == "discounts":
                row = dict(zip(header, values))
                discounts.append(parse_discount(row))
            elif section == "items":
                row = dict(zip(header, values))
                items.append(parse_item(row))

    return discounts, items


def read_discounts_interactive() -> list[Discount]:
    discounts: list[Discount] = []
    print("\n--- Add discounts (leave type empty to finish) ---")
    while True:
        dtype = input("Discount type (fixed/percentage/volume or empty): ").strip().lower()
        if not dtype:
            break
        product_code = input("  Product code (empty for all products): ").strip() or None

        try:
            if dtype == "fixed":
                amount = _read_money("Fixed")
                discounts.append(FixedDiscount(amount, product_code))
            elif dtype == "percentage":
                rate = Decimal(input("  Rate (%) (e.g. 10): "))
                discounts.append(PercentageDiscount(rate, product_code))
            elif dtype == "volume":
                amount = _read_money("Volume")
                min_qty = int(input("  Min quantity (e.g. 10): "))
                discounts.append(VolumeDiscount(amount, min_qty, product_code))
            else:
                print("  Unknown type. Use: fixed, percentage, volume")
                continue
            print("  Discount added.")
        except (ValueError, InvalidOperation) as e:
            print(f"  Invalid input: {e}")
    return discounts


def read_items_interactive() -> list[CartItem]:
    items: list[CartItem] = []
    print("\n--- Add cart items (leave code empty to finish) ---")
    while True:
        code = input("Item code (or empty): ").strip().upper()
        if not code:
            break
        price = _read_money("Price")
        quantity = int(input("  Quantity: "))
        try:
            items.append(CartItem(code, price, quantity))
            print("  Item added.")
        except ValueError as e:
            print(f"  Invalid input: {e}")
    return items


def _read_money(label: str) -> Money:
    amount = int(input(f"  {label} amount (integer): "))
    currency = input(f"  {label} currency (e.g. EUR): ").upper()
    return Money(amount, currency)


def main() -> None:
    print("=== Discount Calculator ===\n")

    if len(sys.argv) == 3 and sys.argv[1] == "--file":
        discounts, items = read_csv(sys.argv[2])
    else:
        discounts = read_discounts_interactive()
        if not discounts:
            print("No discounts provided. Exiting.")
            return

        items = read_items_interactive()
        if not items:
            print("No items provided. Exiting.")
            return

    use_case = CalculateTotalUseCase(discounts)
    totals = use_case.execute(items)

    print("\n=== Result ===")
    for t in totals:
        print(f"  {t.amount} {t.currency}")


if __name__ == "__main__":
    main()
