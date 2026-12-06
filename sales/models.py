from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q

from products.models import Product


class Sale(models.Model):
    # PROTECT: a cashier account that has recorded sales cannot be deleted.
    cashier = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="sales")
    total = models.DecimalField(max_digits=12, decimal_places=2)
    cash_received = models.DecimalField(max_digits=12, decimal_places=2)
    change = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(total__gt=0), name="sale_total_positive"),
            models.CheckConstraint(
                condition=Q(cash_received__gte=F("total")),
                name="sale_cash_covers_total"),
        ]

    def __str__(self):
        return f"Sale #{self.pk}"


class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name="items")
    # PROTECT: a product that was sold cannot be deleted.
    product = models.ForeignKey(
        Product, on_delete=models.PROTECT, related_name="sale_items")
    # Copies, so old sales keep the name and price they were sold at.
    product_name = models.CharField(max_length=100)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gte=1), name="saleitem_quantity_at_least_1"),
        ]

    def __str__(self):
        return f"{self.quantity} x {self.product_name}"