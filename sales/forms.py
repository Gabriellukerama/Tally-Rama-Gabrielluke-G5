from decimal import Decimal

from django import forms
from django.core.exceptions import ValidationError


class SaleForm(forms.Form):
    cash_received = forms.DecimalField(
        label="Cash received (₱)", max_digits=12, decimal_places=2,
        min_value=Decimal("0.01"),
        widget=forms.NumberInput(attrs={"step": "0.01", "min": "0.01"}))

    def __init__(self, *args, products, **kwargs):
        super().__init__(*args, **kwargs)
        self.products = list(products)
        for product in self.products:
            self.fields[f"qty_{product.pk}"] = forms.IntegerField(
                required=False, min_value=0, max_value=product.quantity,
                label=product.name,
                error_messages={
                    "max_value": f"Only {product.quantity} in stock.",
                    "min_value": "Quantity cannot be negative.",
                    "invalid": "Enter a whole number.",
                },
                widget=forms.NumberInput(attrs={
                    "class": "qty-input", "min": 0, "max": product.quantity,
                    "data-price": str(product.price), "placeholder": "0"}))

    def rows(self):
        """(product, quantity field) pairs for the template."""
        return [(p, self[f"qty_{p.pk}"]) for p in self.products]

    def clean(self):
        cleaned = super().clean()
        self.items = []
        total = Decimal("0.00")
        for product in self.products:
            quantity = cleaned.get(f"qty_{product.pk}") or 0
            if quantity > 0:
                self.items.append((product, quantity))
                total += product.price * quantity
        self.total = total
        if not self.errors:
            if not self.items:
                raise ValidationError("Choose at least one product.")
            cash = cleaned.get("cash_received")
            if cash is not None and cash < total:
                self.add_error(
                    "cash_received",
                    f"Cash received is less than the total (₱{total:.2f}).")
        return cleaned