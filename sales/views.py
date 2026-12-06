from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.views import View
from django.views.generic import DetailView

from accounts.models import CustomUser
from products.models import Product
from .forms import SaleForm
from .models import Sale
from .services import SaleError, create_sale


def sales_for(user):
    """Owners see every sale. Everyone else sees only their own."""
    sales = Sale.objects.select_related("cashier").prefetch_related("items")
    if user.role == CustomUser.Role.OWNER:
        return sales
    return sales.filter(cashier=user)


def available_products():
    return list(
        Product.objects.filter(quantity__gt=0)
        .select_related("category").order_by("category__name", "name"))


class SaleCreateView(LoginRequiredMixin, View):
    template_name = "sales/register.html"

    def get(self, request):
        form = SaleForm(products=available_products())
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = SaleForm(request.POST, products=available_products())
        if not form.is_valid():
            messages.error(request, "Please correct the errors below.")
            return render(request, self.template_name, {"form": form})
        try:
            sale = create_sale(
                request.user, form.items, form.cleaned_data["cash_received"])
        except SaleError as error:
            messages.error(request, str(error))
            form = SaleForm(request.POST, products=available_products())
            return render(request, self.template_name, {"form": form})
        messages.success(
            request, f"Sale #{sale.pk} recorded. Change: ₱{sale.change:.2f}")
        return redirect("sale_detail", pk=sale.pk)


class SaleDetailView(LoginRequiredMixin, DetailView):
    template_name = "sales/sale_detail.html"
    context_object_name = "sale"

    def get_queryset(self):
        # A cashier opening another cashier's sale gets a 404.
        return sales_for(self.request.user)