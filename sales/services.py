from decimal import Decimal

from django.db import transaction

from products.models import Product
from .models import Sale, SaleItem


class SaleError(Exception):
    """A sale could not be recorded. The message is safe to show to the user."""


@transaction.atomic
def create_sale(cashier, items, cash_received):
    """items is a list of (product, quantity). Either everything is saved
    (sale, sale items, stock deduction) or nothing is."""
    ids = sorted(product.pk for product, _ in items)
    # Lock the product rows so two cashiers cannot sell the same last unit.
    locked = {
        p.pk: p for p in
        Product.objects.select_for_update().filter(pk__in=ids).order_by("pk")
    }

    total = Decimal("0.00")
    lines = []
    for product, quantity in items:
        current = locked.get(product.pk)
        if current is None:
            raise SaleError(f"{product.name} is no longer available.")
        if quantity > current.quantity:
            raise SaleError(
                f"Only {current.quantity} of {current.name} left in stock.")
        subtotal = current.price * quantity
        total += subtotal
        lines.append((current, quantity, subtotal))

    if cash_received < total:
        raise SaleError(
            f"Cash received (₱{cash_received:.2f}) is less than the total (₱{total:.2f}).")

    sale = Sale.objects.create(
        cashier=cashier, total=total,
        cash_received=cash_received, change=cash_received - total)
    for product, quantity, subtotal in lines:
        SaleItem.objects.create(
            sale=sale, product=product, product_name=product.name,
            unit_price=product.price, quantity=quantity, subtotal=subtotal)
        product.quantity -= quantity
        product.save(update_fields=["quantity"])
    return sale